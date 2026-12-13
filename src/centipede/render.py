"""Draws a world. Later draws sit on top of earlier ones."""

import pygame

from centipede import config
from centipede.assets import Assets
from centipede.entities import frame_index
from centipede.world import World


def draw_world(screen: pygame.Surface, world: World, assets: Assets) -> None:
    screen.fill(config.BACKGROUND)
    for (column, row), damage in world.field:
        screen.blit(assets.mushroom[damage], (column * config.TILE, row * config.TILE))

    player = world.player
    screen.blit(assets.player[frame_index(player.age, 4, 6)], player.rect)
    screen.blit(assets.bullet, world.bullet.rect)
    screen.blit(assets.bomb[frame_index(world.bomb.age, 4, 4)], world.bomb.rect)
    screen.blit(assets.spider[frame_index(world.spider.age, 1, 2)], world.spider.rect)
    for segment in world.segments:
        screen.blit(assets.centipede[frame_index(segment.age, 4, 2)], segment.rect)
    for explosion in world.explosions:
        frame = frame_index(explosion.age, 1, len(assets.explosion))
        screen.blit(assets.explosion[frame], explosion.rect)
