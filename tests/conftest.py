import os
import random
from collections.abc import Iterator
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import pytest

from centipede import config
from centipede.app import App
from centipede.field import MushroomField
from centipede.scores import HighScores
from centipede.world import World


class Keys:
    def __init__(self, *held: int) -> None:
        self.held = set(held)

    def __getitem__(self, key: int) -> bool:
        return key in self.held


@pytest.fixture
def screen() -> Iterator[pygame.Surface]:
    pygame.init()
    yield pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.quit()


@pytest.fixture
def app(screen: pygame.Surface, tmp_path: Path) -> App:
    return App(screen, HighScores(tmp_path / "scores.json"), random.Random(0))


@pytest.fixture
def world() -> World:
    """A world with nothing in it that could get in the way: add what the test needs."""
    world = World(random.Random(0))
    world.field = MushroomField()
    world.segments.clear()
    world._update_spider = lambda: None  # type: ignore[method-assign]
    world._update_bomb = lambda: None  # type: ignore[method-assign]
    return world
