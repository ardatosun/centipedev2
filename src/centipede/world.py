"""The rules of one game, from the first tick until the player is hit."""

import random
from dataclasses import dataclass

from centipede import config
from centipede.entities import (
    Bomb,
    Bullet,
    Explosion,
    Player,
    Segment,
    Spider,
    cell_of,
)
from centipede.field import MushroomField

_MOVES_BEFORE_A_SWAP = 2


@dataclass(frozen=True, slots=True)
class Controls:
    """The keys held during one tick."""

    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    fire: bool = False


class World:
    def __init__(self, rng: random.Random) -> None:
        self._rng = rng
        self.player = Player()
        self.bullet = Bullet()
        self.segments = [
            Segment(index * config.TILE, -config.TILE) for index in range(config.CENTIPEDE_LENGTH)
        ]
        self.spider = Spider(rng)
        self.field = MushroomField.random(rng)
        self.bomb = Bomb(rng)
        self.explosions: list[Explosion] = []
        self.score = 0
        self.over = False

    def tick(self, controls: Controls, tick_count: int) -> None:
        """Advance one tick. The order of the steps below is part of the game's behaviour."""
        if controls.fire and self.bullet.ready:
            self.bullet.fire(self.player.rect)

        self._advance_into_obstacles()
        self._hit_mushroom()
        self._update_spider()
        self._update_bomb()
        self._check_player()

        if tick_count % config.PLAYER_MOVE_EVERY_TICKS == 0:
            self.player.move(
                up=controls.up, down=controls.down, left=controls.left, right=controls.right
            )
        self._step_entities()

    def _advance_into_obstacles(self) -> None:
        """Turn segments that face a mushroom and remove the one that has been shot."""
        for segment in list(self.segments):
            if segment.cell_ahead in self.field:
                segment.turn()
            if not self.bullet.ready and self._bullet_hits(segment):
                self._shoot(segment)

    def _bullet_hits(self, segment: Segment) -> bool:
        column, row = cell_of(self.bullet.rect)
        if cell_of(segment.rect) == (column, row):
            return True
        swapped = self.bullet.moves >= _MOVES_BEFORE_A_SWAP and segment.moved_sideways
        return swapped and cell_of(segment.rect) == (column, row + 1)

    def _shoot(self, segment: Segment) -> None:
        self.segments.remove(segment)
        cell = cell_of(segment.rect)
        self.field.plant(cell)
        self.score += config.SEGMENT_POINTS
        if self.field.hit(cell):
            self.score += config.MUSHROOM_POINTS
        self.bullet.reset()

    def _hit_mushroom(self) -> None:
        if (
            not self.bullet.ready
            and self.bullet.moves
            and self.field.hit(cell_of(self.bullet.rect))
        ):
            self.score += config.MUSHROOM_POINTS
            self.bullet.reset()

    def _update_spider(self) -> None:
        if not self.spider.active and self._rng.randint(0, config.SPIDER_SPAWN_ODDS) == 0:
            self.spider.activate()
        if self.spider.rect.colliderect(self.bullet.rect):
            self._explode(self.spider.rect.topleft)
            self.spider.deactivate()
            self.bullet.reset()
            self.score += config.SPIDER_POINTS

    def _update_bomb(self) -> None:
        if not self.bomb.active:
            if self._rng.randint(0, config.BOMB_SPAWN_ODDS) == 0:
                self.bomb.activate()
        elif self.bomb.pending_drop is not None:
            column, row = self.bomb.pending_drop
            if self._rng.randint(1, 5) == 1 and row > 1:
                self.field.plant((column, row))
                self.bomb.pending_drop = None
        if self.bomb.rect.colliderect(self.bullet.rect):
            self._explode(self.bomb.rect.topleft)
            self.bomb.deactivate()
            self.bullet.reset()
            self.score += config.BOMB_POINTS

    def _check_player(self) -> None:
        player = self.player.rect
        enemies = (
            player.collidelist([segment.rect for segment in self.segments]) != -1,
            player.colliderect(self.spider.rect),
            player.colliderect(self.bomb.rect),
        )
        for touched in enemies:
            if touched:
                self._explode(player.topleft)
                self.over = True

    def _explode(self, position: tuple[int, int]) -> None:
        self.explosions.append(Explosion(position))

    def _step_entities(self) -> None:
        self.bullet.step()
        self.spider.step()
        self.bomb.step()
        for segment in self.segments:
            segment.step()
        for explosion in self.explosions:
            explosion.step()
        self.explosions = [e for e in self.explosions if not e.finished]
