"""The window and the main loop."""

import random
from collections.abc import Iterable
from pathlib import Path

import pygame

from centipede import config
from centipede.assets import Assets
from centipede.scenes import TITLE, Context, HeldKeys, Menu, Scene
from centipede.scores import HighScores


class App:
    def __init__(self, screen: pygame.Surface, scores: HighScores, rng: random.Random) -> None:
        self.context = Context(screen, Assets.load(), scores, rng)
        self.scene: Scene = Menu(self.context)

    def step(self, events: Iterable[pygame.event.Event], keys: HeldKeys) -> bool:
        """Run one tick. Return ``False`` once the game should close."""
        self.context.tick += 1
        for event in events:
            if event.type == pygame.QUIT:
                self.context.quit_requested = True
            elif event.type == pygame.KEYDOWN:
                self.scene = self.scene.handle(event) or self.scene
        self.scene = self.scene.update(keys) or self.scene
        return not self.context.quit_requested


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    scores_path = Path(pygame.system.get_pref_path("ardatosun", "centipede")) / "high_scores.json"
    app = App(screen, HighScores(scores_path), random.Random())
    clock = pygame.time.Clock()
    running = True
    while running:
        clock.tick(config.TICKS_PER_SECOND)
        running = app.step(pygame.event.get(), pygame.key.get_pressed())
        pygame.display.flip()
    pygame.quit()
