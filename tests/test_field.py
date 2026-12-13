import random

from centipede.field import MushroomField


def test_mushroom_takes_three_hits() -> None:
    field = MushroomField()
    field.plant((4, 5))

    assert [field.hit((4, 5)) for _ in range(4)] == [True, True, True, False]


def test_positions_off_the_board_are_empty_and_cannot_be_planted() -> None:
    field = MushroomField()

    for cell in [(-1, 0), (0, -1), (30, 0), (0, 40)]:
        field.plant(cell)
        assert cell not in field


def test_starting_layout_stays_above_the_player_area() -> None:
    field = MushroomField.random(random.Random(1))

    assert all(column < 28 and row < 30 for (column, row), _ in field)
