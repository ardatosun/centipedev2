"""The high-score table and its file."""

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

TABLE_SIZE = 9
_FORMAT_VERSION = 1


@dataclass(frozen=True, slots=True)
class Entry:
    name: str
    score: int


DEFAULT_ENTRIES = tuple(Entry("AAA", score) for score in (999, 888, 777, 666, 555, 444, 333, 22, 1))


class HighScores:
    def __init__(self, path: Path) -> None:
        self._path = path
        self.entries = self._load()

    def add(self, name: str, score: int) -> None:
        """Insert a score above any equal one. Scores below the whole table are dropped."""
        for position, entry in enumerate(self.entries):
            if score >= entry.score:
                self.entries.insert(position, Entry(name, score))
                del self.entries[TABLE_SIZE:]
                self._save()
                return

    def _load(self) -> list[Entry]:
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            if data["version"] != _FORMAT_VERSION:
                raise ValueError(f"unsupported version {data['version']}")
            return [Entry(str(e["name"]), int(e["score"])) for e in data["entries"]][:TABLE_SIZE]
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError) as error:
            logger.warning("Ignoring unreadable high-score file %s: %s", self._path, error)
        return list(DEFAULT_ENTRIES)

    def _save(self) -> None:
        data = {
            "version": _FORMAT_VERSION,
            "entries": [{"name": e.name, "score": e.score} for e in self.entries],
        }
        temporary = self._path.with_suffix(".tmp")
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(json.dumps(data), encoding="utf-8")
            os.replace(temporary, self._path)
        except OSError as error:
            logger.warning("Could not save high scores to %s: %s", self._path, error)
