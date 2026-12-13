# Centipede

A Centipede remake using pygame, first made for a game programming course at university.

![Game demo](docs/demo.gif)

## Play

Install [uv](https://docs.astral.sh/uv/), then run:

```sh
uv run centipede
```

Without uv, on Python 3.12 or newer: `pip install .` and then `centipede`.

## Controls

| Key | Action |
|---|---|
| Arrows | Move; choose a menu entry |
| Space | Shoot |
| Enter | Select; play again after game over |
| S | Save your score after game over |
| Esc | Back |

Don't touch the spider, the bomb or the centipede. Mushrooms take three hits.

High scores are kept in your user data folder.

Text is set in Freckle Face by Astigmatic, under the
[SIL Open Font License](src/centipede/assets/fonts/OFL.txt).

## Development

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
