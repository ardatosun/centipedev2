"""The screens of the game.

A scene reacts to key presses in ``handle`` and advances and draws one tick in ``update``.
Either may return the scene that replaces it.
"""

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Protocol

import pygame

from centipede import config
from centipede.assets import Assets
from centipede.render import draw_world
from centipede.scores import HighScores
from centipede.world import Controls, World

TITLE = "Centipede"
NAME_LENGTH = 3
MENU_PLAY, MENU_HIGH_SCORES, MENU_INSTRUCTIONS, MENU_QUIT = range(4)


class HeldKeys(Protocol):
    def __getitem__(self, key: int, /) -> bool: ...


@dataclass
class Context:
    """State shared by all scenes."""

    screen: pygame.Surface
    assets: Assets
    scores: HighScores
    rng: random.Random
    tick: int = 0
    menu_selection: int = MENU_PLAY
    player_name: list[str] = field(default_factory=lambda: ["A"] * NAME_LENGTH)
    quit_requested: bool = False

    def blit_centered(self, image: pygame.Surface, center_x: float, y: float) -> pygame.Rect:
        return self.screen.blit(image, (center_x - image.get_width() / 2, y))


class Scene(ABC):
    def __init__(self, context: Context) -> None:
        self.context = context

    def handle(self, event: pygame.event.Event) -> "Scene | None":
        return None

    @abstractmethod
    def update(self, keys: HeldKeys) -> "Scene | None": ...

    def _clear(self) -> None:
        self.context.screen.fill(config.BACKGROUND)


class Menu(Scene):
    def __init__(self, context: Context) -> None:
        super().__init__(context)
        self._clear()

    def handle(self, event: pygame.event.Event) -> Scene | None:
        context = self.context
        if event.key == pygame.K_DOWN:
            context.menu_selection = min(context.menu_selection + 1, MENU_QUIT)
        elif event.key == pygame.K_UP:
            context.menu_selection = max(context.menu_selection - 1, MENU_PLAY)
        elif event.key == pygame.K_RETURN:
            if context.menu_selection == MENU_QUIT:
                context.quit_requested = True
            elif context.menu_selection == MENU_PLAY:
                return Play(context)
            elif context.menu_selection == MENU_HIGH_SCORES:
                return HighScoreTable(context)
            else:
                return Instructions(context)
        return None

    def update(self, keys: HeldKeys) -> None:
        context, assets = self.context, self.context.assets
        pygame.display.set_caption(TITLE)
        context.screen.blit(assets.menu_header[context.tick % 2], (0, 0))
        context.screen.blit(assets.menu_footer, (0, 625))
        for index, (frames, y) in enumerate(
            zip(assets.menu_buttons, (200, 325, 425, 525), strict=True)
        ):
            context.screen.blit(frames[index == context.menu_selection], (0, y))


class Play(Scene):
    def __init__(self, context: Context) -> None:
        super().__init__(context)
        self.world = World(context.rng)
        self._clear()

    def update(self, keys: HeldKeys) -> Scene | None:
        controls = Controls(
            up=keys[pygame.K_UP],
            down=keys[pygame.K_DOWN],
            left=keys[pygame.K_LEFT],
            right=keys[pygame.K_RIGHT],
            fire=keys[pygame.K_SPACE],
        )
        self.world.tick(controls, self.context.tick)
        pygame.display.set_caption(f"Score : {self.world.score}")
        draw_world(self.context.screen, self.world, self.context.assets)
        return GameOver(self.context, self.world.score) if self.world.over else None


class GameOver(Scene):
    """Text drawn over the frozen board of the game that just ended."""

    def __init__(self, context: Context, score: int) -> None:
        super().__init__(context)
        self.score = score

    def handle(self, event: pygame.event.Event) -> Scene | None:
        if event.key == pygame.K_RETURN:
            return Play(self.context)
        if event.key == pygame.K_ESCAPE:
            self.context.menu_selection = MENU_PLAY
            return Menu(self.context)
        if event.key == pygame.K_s:
            return NameEntry(self.context, self.score)
        return None

    def update(self, keys: HeldKeys) -> None:
        context, assets = self.context, self.context.assets
        center = config.SCREEN_WIDTH / 2
        title = assets.title_font.render("GAME OVER!", True, config.TEXT_COLOR)
        top = title_top(assets)
        context.blit_centered(title, center, top - 200)
        for text, offset in (
            ("Hit [S] to Save", 210),
            ("Hit Enter to Start Again", 90),
            ("Hit Escape for Menu", 150),
        ):
            image = assets.prompt_font.render(text, True, config.TEXT_COLOR)
            context.blit_centered(image, center, top + offset)


def title_top(assets: Assets) -> float:
    """The vertical position the game-over texts are laid out around."""
    return config.SCREEN_HEIGHT / 2 - assets.title_font.size("GAME OVER!")[1] / 2


class NameEntry(Scene):
    """Three initials, drawn over the game-over screen."""

    def __init__(self, context: Context, score: int) -> None:
        super().__init__(context)
        self.score = score
        self.cursor = 0
        self._drawn: pygame.Rect | None = None

    def handle(self, event: pygame.event.Event) -> Scene | None:
        name = self.context.player_name
        if event.key == pygame.K_ESCAPE:
            return Menu(self.context)
        if event.key == pygame.K_RETURN:
            return self._save()
        if event.key == pygame.K_BACKSPACE:
            if self.cursor:
                self.cursor -= 1
                name[self.cursor] = "A"
        elif len(event.unicode) == 1 and event.unicode.isascii() and event.unicode.isalnum():
            name[self.cursor] = event.unicode.upper()
            self.cursor += 1
            if self.cursor == NAME_LENGTH:
                return self._save()
        return None

    def update(self, keys: HeldKeys) -> None:
        context, assets = self.context, self.context.assets
        if self._drawn:
            context.screen.fill(config.BACKGROUND, self._drawn)
        image = assets.title_font.render("".join(context.player_name), True, config.TEXT_COLOR)
        self._drawn = context.blit_centered(image, config.SCREEN_WIDTH / 2, title_top(assets) + 300)

    def _save(self) -> Scene:
        self.context.scores.add("".join(self.context.player_name), self.score)
        return Menu(self.context)


class _SubMenu(Scene):
    """A screen that Escape closes, returning to the menu entry that opened it."""

    menu_entry: int

    def __init__(self, context: Context) -> None:
        super().__init__(context)
        self._clear()

    def handle(self, event: pygame.event.Event) -> Scene | None:
        if event.key != pygame.K_ESCAPE:
            return None
        self.context.menu_selection = self.menu_entry
        return Menu(self.context)


class HighScoreTable(_SubMenu):
    menu_entry = MENU_HIGH_SCORES

    def update(self, keys: HeldKeys) -> None:
        context, assets = self.context, self.context.assets
        pygame.display.set_caption(TITLE)
        title = assets.title_font.render("High Scores", True, config.TEXT_COLOR)
        context.screen.blit(assets.high_score_footer, (0, 719))
        context.blit_centered(title, config.SCREEN_WIDTH / 2, 40)
        for rank, entry in enumerate(context.scores.entries):
            y = 150 + 60 * rank
            for text, center in (
                (f"{rank + 1}. {entry.name}", config.SCREEN_WIDTH / 4),
                (str(entry.score), 3 * config.SCREEN_WIDTH / 4),
            ):
                image = assets.score_font.render(text, True, config.TEXT_COLOR)
                context.blit_centered(image, center, y)


class Instructions(_SubMenu):
    menu_entry = MENU_INSTRUCTIONS
    _TICKS_PER_FRAME = 10

    def __init__(self, context: Context) -> None:
        super().__init__(context)
        self._frame = 0

    def update(self, keys: HeldKeys) -> None:
        context, assets = self.context, self.context.assets
        pygame.display.set_caption(TITLE)
        if context.tick % self._TICKS_PER_FRAME:
            return
        self._frame += 1
        context.screen.blit(assets.instruction_footer, (0, 600))
        for position, frames in assets.instruction_panels:
            context.screen.blit(frames[self._frame % len(frames)], position)
