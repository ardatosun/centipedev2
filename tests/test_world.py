import random

from centipede.entities import Segment
from centipede.world import Controls, World

FIRE = Controls(fire=True)
IDLE = Controls()


def run(world: World, ticks: int, controls: Controls = IDLE) -> None:
    for tick in range(1, ticks + 1):
        world.tick(controls, tick)


def test_new_game_starts_with_twelve_segments_and_no_score() -> None:
    world = World(random.Random(0))

    assert [s.rect.topleft for s in world.segments] == [(20 * i, -20) for i in range(12)]
    assert world.score == 0


def test_held_arrow_moves_the_player_every_third_tick(world: World) -> None:
    run(world, 9, Controls(left=True))

    assert world.player.rect.x == 300 - 3 * 20


def test_shooting_a_segment_leaves_a_damaged_mushroom_worth_thirteen(world: World) -> None:
    target = Segment(300, 500)
    target.turn_ticks = 100
    world.segments.append(target)

    run(world, 15, FIRE)

    assert not world.segments
    assert list(world.field) == [((15, 25), 1)]
    assert world.score == 13


def test_bullet_cannot_slip_past_a_segment_moving_across_it(world: World) -> None:
    world.tick(FIRE, 1)
    world.tick(Controls(), 2)
    bullet_row = world.bullet.rect.y // 20
    world.segments.append(Segment(280, bullet_row * 20))

    world.tick(Controls(), 3)
    world.tick(Controls(), 4)

    assert not world.segments


def test_parked_bullet_does_not_damage_mushrooms(world: World) -> None:
    for row in range(40):
        world.field.plant((25, row))

    run(world, 10)

    assert world.score == 0
    assert all(damage == 0 for _, damage in world.field)


def test_right_moving_segment_at_the_wall_ignores_a_mushroom_behind_it(world: World) -> None:
    segment = Segment(580, 100)
    world.segments.append(segment)
    world.field.plant((28, 5))

    world._advance_into_obstacles()

    assert segment.heading_right


def test_touching_a_segment_ends_the_game(world: World) -> None:
    segment = Segment(300, 700)
    segment.turn_ticks = 100
    world.segments.append(segment)

    world.tick(Controls(), 1)

    assert world.over
    assert len(world.explosions) == 1
