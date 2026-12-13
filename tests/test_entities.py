import random

import pytest

from centipede.entities import Bomb, Bullet, Player, Segment, Spider, frame_index


def test_player_stays_inside_its_area() -> None:
    player = Player()
    for _ in range(40):
        player.move(up=True, down=False, left=True, right=False)
    assert player.rect.topleft == (0, 600)

    for _ in range(40):
        player.move(up=False, down=True, left=False, right=True)
    assert player.rect.topleft == (580, 780)


def test_bullet_climbs_one_tile_per_tick_and_reloads_off_screen() -> None:
    bullet = Bullet()
    bullet.fire(Player().rect)
    assert bullet.rect.topleft == (308, 706)

    ticks = 0
    while not bullet.ready:
        bullet.step()
        ticks += 1

    assert ticks == 38


def test_segment_spends_one_tick_turning_at_a_wall() -> None:
    segment = Segment(560, 100)
    trace = []
    for _ in range(4):
        segment.step()
        trace.append(segment.rect.topleft)

    assert trace == [(580, 100), (580, 120), (560, 120), (540, 120)]


def test_segment_pauses_one_tick_after_turning_at_a_mushroom() -> None:
    segment = Segment(300, 100)
    segment.turn()
    trace = []
    for _ in range(3):
        segment.step()
        trace.append(segment.rect.topleft)

    assert trace == [(300, 120), (280, 120), (260, 120)]


@pytest.mark.parametrize("start_x", [0, 220])
def test_segment_never_leaves_the_board(start_x: int) -> None:
    segment = Segment(start_x, -20)
    for _ in range(20_000):
        segment.step()
        assert 0 <= segment.rect.x <= 580
        assert -20 <= segment.rect.y <= 780


def test_segment_climbs_back_up_and_then_descends_again() -> None:
    segment = Segment(0, -20)
    rows = []
    for _ in range(5_000):
        segment.step()
        rows.append(segment.rect.y)

    bottom = rows.index(780)
    top = rows.index(0, bottom)
    assert 780 in rows[top:]


def test_spider_moves_ten_across_and_five_down_or_up() -> None:
    spider = Spider(random.Random(3))
    spider.activate()
    for _ in range(30):
        before = spider.rect.topleft
        spider.step()
        if not spider.active:
            break
        assert abs(spider.rect.x - before[0]) in (0, 10)
        assert abs(spider.rect.y - before[1]) == 5


def test_destroyed_bomb_forgets_its_pending_mushroom() -> None:
    bomb = Bomb(random.Random(0))
    bomb.activate()
    while bomb.pending_drop is None:
        bomb.step()

    bomb.deactivate()

    assert bomb.pending_drop is None


def test_animation_holds_the_first_frame_then_cycles() -> None:
    assert [frame_index(age, 4, 2) for age in (0, 4, 8, 12)] == [0, 0, 1, 0]
