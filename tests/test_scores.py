from pathlib import Path

from centipede.scores import DEFAULT_ENTRIES, Entry, HighScores


def test_table_is_capped_and_survives_a_restart(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "scores.json"
    HighScores(path).add("ADA", 500)

    entries = HighScores(path).entries

    assert entries[5] == Entry("ADA", 500)
    assert len(entries) == 9


def test_score_below_the_table_is_dropped(tmp_path: Path) -> None:
    scores = HighScores(tmp_path / "scores.json")

    scores.add("ZZZ", 0)

    assert scores.entries == list(DEFAULT_ENTRIES)


def test_corrupt_file_falls_back_to_the_defaults(tmp_path: Path) -> None:
    path = tmp_path / "scores.json"
    path.write_text("{not json", encoding="utf-8")

    assert HighScores(path).entries == list(DEFAULT_ENTRIES)
