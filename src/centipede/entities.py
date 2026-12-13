"""The moving things. They hold state and movement rules and never draw themselves."""

import random
from enum import Enum

import pygame

from centipede import config
from centipede.field import Cell

TILE = config.TILE


def frame_index(age: int, ticks_per_frame: int, frame_count: int) -> int:
    """Return the animation frame for a sprite that has been updated ``age`` times."""
    return max(0, age // ticks_per_frame - 1) % frame_count


def cell_of(rect: pygame.Rect) -> Cell:
    return rect.x // TILE, rect.y // TILE


class Player:
    def __init__(self) -> None:
        self.rect = pygame.Rect(config.PLAYER_START, (TILE, TILE))
        self.age = 0

    def move(self, *, up: bool, down: bool, left: bool, right: bool) -> None:
        self.age += 1
        if up:
            self.rect.y = max(self.rect.y - TILE, config.PLAYER_TOP)
        if down:
            self.rect.y = min(self.rect.y + TILE, config.PLAYER_BOTTOM)
        if left:
            self.rect.x = max(self.rect.x - TILE, 0)
        if right:
            self.rect.x = min(self.rect.x + TILE, config.PLAYER_RIGHT)


class Bullet:
    """The single shot. It can be fired again once it has left the screen or hit something."""

    _PARKED_Y = -100

    def __init__(self) -> None:
        self.rect = pygame.Rect((-100, self._PARKED_Y), config.BULLET_SIZE)
        self.ready = True
        self.moves = 0

    def fire(self, origin: pygame.Rect) -> None:
        self.rect.topleft = (origin.x + config.BULLET_OFFSET[0], origin.y + config.BULLET_OFFSET[1])
        self.ready = False
        self.moves = 0

    def reset(self) -> None:
        self.rect.y = self._PARKED_Y
        self.ready = True

    def step(self) -> None:
        self.moves += 1
        if self.rect.y <= -TILE:
            self.rect.y = -TILE
            self.ready = True
        else:
            self.rect.y -= config.BULLET_SPEED


class Segment:
    """One centipede segment."""

    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, TILE, TILE)
        self.previous_x = x
        self.heading_right = True
        self.heading_down = True
        self.turn_ticks = 0
        self.age = 0

    @property
    def moved_sideways(self) -> bool:
        return self.rect.x != self.previous_x

    @property
    def cell_ahead(self) -> Cell:
        column, row = cell_of(self.rect)
        return column + (1 if self.heading_right else -1), row

    def turn(self) -> None:
        """Reverse direction and move one row, bouncing off the top and bottom edges."""
        self.turn_ticks = config.CENTIPEDE_TURN_TICKS
        self.heading_right = not self.heading_right
        if self.heading_down and self.rect.y + TILE > config.SCREEN_HEIGHT - TILE:
            self.heading_down = False
        elif not self.heading_down and self.rect.y - TILE < 0:
            self.heading_down = True
        self.rect.y += TILE if self.heading_down else -TILE

    def step(self) -> None:
        self.previous_x = self.rect.x
        self.age += 1
        if self.turn_ticks > 0:
            self.turn_ticks -= 1
        if self.turn_ticks:
            return

        dx = TILE if self.heading_right else -TILE
        self.rect.x += dx
        if 0 <= self.rect.x <= config.SCREEN_WIDTH - TILE:
            return

        hit_right_wall = dx > 0
        self.rect.x -= dx
        self.turn()
        self.turn_ticks -= 1
        if hit_right_wall and self.rect.y >= config.SCREEN_HEIGHT - TILE:
            self.rect.x -= TILE


class SpiderMove(Enum):
    """``(horizontal factor, vertical velocity)``."""

    DIAGONAL_DOWN = (1, config.SPIDER_SPEED_Y)
    DIAGONAL_UP = (1, -config.SPIDER_SPEED_Y)
    UP = (0, -config.SPIDER_SPEED_Y)
    DOWN = (0, config.SPIDER_SPEED_Y)


class Spider:
    WIDTH = 2 * TILE
    _LEFT_SPAWN = -2 * TILE
    _RIGHT_SPAWN = config.SCREEN_WIDTH

    def __init__(self, rng: random.Random) -> None:
        self._rng = rng
        self.rect = pygame.Rect(0, 700, self.WIDTH, TILE)
        self.active = False
        self.age = 0
        self._leg_ticks = 0
        self._move = SpiderMove.UP
        self._enter_from_random_side()

    def activate(self) -> None:
        self.active = True
        self._enter_from_random_side()

    def deactivate(self) -> None:
        self.rect.x = self._LEFT_SPAWN
        self.active = False

    def step(self) -> None:
        if not self.active:
            return
        self.age += 1
        if self._leg_ticks == 0:
            self._leg_ticks = self._rng.randint(*config.SPIDER_LEG_TICKS)
            self._move = list(SpiderMove)[self._rng.randint(1, len(SpiderMove)) - 1]

        horizontal, vertical = self._move.value
        direction = 1 if self.heading_right else -1
        self.rect.x += horizontal * direction * config.SPIDER_SPEED_X
        self.rect.y += vertical
        self._bounce()

        if not self._LEFT_SPAWN <= self.rect.x <= self._RIGHT_SPAWN:
            self.deactivate()
        self._leg_ticks -= 1

    def _bounce(self) -> None:
        if self.rect.y >= config.PLAYER_BOTTOM:
            diagonal = self._move is SpiderMove.DIAGONAL_DOWN
            self._move = SpiderMove.DIAGONAL_UP if diagonal else SpiderMove.UP
        if self.rect.y <= config.PLAYER_TOP:
            diagonal = self._move is SpiderMove.DIAGONAL_UP
            self._move = SpiderMove.DIAGONAL_DOWN if diagonal else SpiderMove.DOWN

    def _enter_from_random_side(self) -> None:
        self.heading_right = self._rng.randint(1, 2) == 1
        self.rect.x = self._LEFT_SPAWN if self.heading_right else self._RIGHT_SPAWN


class Bomb:
    """Falls down the board and sometimes leaves a mushroom behind."""

    def __init__(self, rng: random.Random) -> None:
        self._rng = rng
        self.rect = pygame.Rect(0, -TILE, TILE, TILE)
        self.active = False
        self.age = 0
        self.pending_drop: Cell | None = None

    def activate(self) -> None:
        self.active = True
        self.rect.x = self._rng.randint(0, config.COLUMNS - 1) * TILE

    def deactivate(self) -> None:
        self.rect.y = -2 * TILE
        self.active = False
        self.pending_drop = None

    def step(self) -> None:
        if not self.active:
            return
        self.age += 1
        if self._rng.randint(1, 5) == 1 and self.rect.y % TILE == 0:
            column, row = cell_of(self.rect)
            self.pending_drop = (column, row + 1)
        self.rect.y += config.BOMB_SPEED
        if self.rect.y >= config.SCREEN_HEIGHT - TILE:
            self.deactivate()


class Explosion:
    DURATION = 11

    def __init__(self, position: tuple[int, int]) -> None:
        self.rect = pygame.Rect(position, (TILE, TILE))
        self.age = 0

    @property
    def finished(self) -> bool:
        return self.age >= self.DURATION

    def step(self) -> None:
        self.age += 1
