"""Images and fonts, loaded once after the window exists."""

from dataclasses import dataclass
from pathlib import Path

import pygame

from centipede import config

ASSETS = Path(__file__).parent / "assets"
Frames = tuple[pygame.Surface, ...]


def _image(name: str) -> pygame.Surface:
    return pygame.image.load(ASSETS / "images" / f"{name}.png").convert()


def _images(prefix: str, count: int) -> Frames:
    return tuple(_image(f"{prefix}{number}") for number in range(1, count + 1))


def _sprites(prefix: str, count: int) -> Frames:
    frames = _images(prefix, count)
    for frame in frames:
        frame.set_colorkey(config.TRANSPARENT)
    return frames


def _font(size: int) -> pygame.font.Font:
    return pygame.font.Font(ASSETS / "fonts" / "FreckleFace-Regular.ttf", size)


@dataclass(frozen=True, slots=True)
class Assets:
    player: Frames
    centipede: Frames
    spider: Frames
    bomb: Frames
    explosion: Frames
    mushroom: Frames
    bullet: pygame.Surface

    menu_header: Frames
    menu_buttons: tuple[Frames, ...]
    """One ``(idle, selected)`` pair per menu entry."""
    menu_footer: pygame.Surface
    high_score_footer: pygame.Surface
    instruction_panels: tuple[tuple[tuple[int, int], Frames], ...]
    """Screen position and animation frames of each instructions panel."""
    instruction_footer: pygame.Surface

    title_font: pygame.font.Font
    prompt_font: pygame.font.Font
    score_font: pygame.font.Font

    @classmethod
    def load(cls) -> "Assets":
        explosion = _sprites("expo", 6)
        bullet = pygame.Surface(config.BULLET_SIZE)
        bullet.fill(config.BULLET_COLOR)
        return cls(
            player=_sprites("player", 6),
            centipede=_sprites("centipede", 2),
            spider=_sprites("spider", 2),
            bomb=_sprites("bomb", 4),
            explosion=explosion + explosion[-2::-1],
            mushroom=_sprites("shroom", 3),
            bullet=bullet,
            menu_header=_images("menu_centi", 2),
            menu_buttons=tuple(
                _images(f"menu_{name}", 2) for name in ("play", "high", "ins", "quit")
            ),
            menu_footer=_image("menu_footer"),
            high_score_footer=_image("high_footer"),
            instruction_panels=(
                ((0, 0), _images("instructions", 4)),
                ((300, 0), _images("instructions_up", 4)),
                ((0, 200), _images("instructions_shroom", 6)),
                ((300, 200), _images("instructions_bomb", 4)),
                ((0, 400), _images("instructions_sp", 4)),
                ((300, 400), _images("instructions_centi", 4)),
            ),
            instruction_footer=_image("instructions_footerAAA"),
            title_font=_font(70),
            prompt_font=_font(40),
            score_font=_font(50),
        )
