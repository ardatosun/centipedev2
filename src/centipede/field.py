"""The mushroom grid."""

import random
from collections.abc import Iterator

from centipede import config

Cell = tuple[int, int]
"""A grid position as ``(column, row)``."""


class MushroomField:
    """Mushrooms on the grid. Positions outside the board are always empty."""

    def __init__(self) -> None:
        self._damage: dict[Cell, int] = {}

    @classmethod
    def random(cls, rng: random.Random) -> "MushroomField":
        field = cls()
        for _ in range(config.STARTING_MUSHROOMS):
            row = rng.randint(0, config.STARTING_MUSHROOM_ROWS - 1)
            column = rng.randint(0, config.STARTING_MUSHROOM_COLUMNS - 1)
            field.plant((column, row))
        return field

    def __contains__(self, cell: object) -> bool:
        return cell in self._damage

    def __iter__(self) -> Iterator[tuple[Cell, int]]:
        """Yield each mushroom with the number of hits it has taken."""
        return iter(self._damage.items())

    def plant(self, cell: Cell) -> None:
        """Grow a fresh mushroom, replacing a damaged one."""
        column, row = cell
        if 0 <= column < config.COLUMNS and 0 <= row < config.ROWS:
            self._damage[cell] = 0

    def hit(self, cell: Cell) -> bool:
        """Damage the mushroom at ``cell``. Return whether there was one."""
        if cell not in self._damage:
            return False
        self._damage[cell] += 1
        if self._damage[cell] >= config.MUSHROOM_HITS:
            del self._damage[cell]
        return True
