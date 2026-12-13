import pygame
import pytest

from centipede.app import App
from centipede.scenes import GameOver, Instructions, Menu, NameEntry, Play
from conftest import Keys


def press(app: App, key: int, text: str = "") -> bool:
    return app.step([pygame.event.Event(pygame.KEYDOWN, key=key, unicode=text)], Keys(key))


def end_game(app: App, score: int = 0) -> None:
    press(app, pygame.K_RETURN)
    app.scene = GameOver(app.context, score)


def test_one_press_moves_the_menu_one_step_even_if_held(app: App) -> None:
    press(app, pygame.K_DOWN)
    for _ in range(5):
        app.step([], Keys(pygame.K_DOWN))

    assert app.context.menu_selection == 1


def test_quit_entry_and_window_close_stop_the_game(app: App) -> None:
    for _ in range(3):
        press(app, pygame.K_DOWN)
    assert press(app, pygame.K_RETURN) is False


def test_window_can_be_closed_during_name_entry(app: App) -> None:
    end_game(app)
    press(app, pygame.K_s, "s")

    assert app.step([pygame.event.Event(pygame.QUIT)], Keys()) is False


def test_escape_returns_to_the_entry_that_opened_the_screen(app: App) -> None:
    press(app, pygame.K_DOWN)
    press(app, pygame.K_DOWN)
    press(app, pygame.K_RETURN)
    assert isinstance(app.scene, Instructions)

    press(app, pygame.K_ESCAPE)

    assert isinstance(app.scene, Menu)
    assert app.context.menu_selection == 2


def test_new_game_after_game_over_starts_fresh(app: App) -> None:
    press(app, pygame.K_RETURN)
    assert isinstance(app.scene, Play)
    first = app.scene.world
    first.score = 500
    app.scene = GameOver(app.context, first.score)

    press(app, pygame.K_RETURN)

    assert isinstance(app.scene, Play)
    assert app.scene.world.score == 0
    assert app.scene.world.player.rect.topleft == (300, 700)


def test_third_initial_saves_the_score(app: App) -> None:
    end_game(app, 1000)
    press(app, pygame.K_s, "s")

    for letter in "ada":
        press(app, ord(letter), letter)

    assert isinstance(app.scene, Menu)
    assert app.context.scores.entries[0].name == "ADA"


@pytest.mark.parametrize(
    ("key", "text"),
    [(pygame.K_BACKSPACE, "\b"), (pygame.K_SPACE, " "), (pygame.K_TAB, "\t")],
)
def test_unusual_keys_in_name_entry_are_harmless(app: App, key: int, text: str) -> None:
    end_game(app)
    press(app, pygame.K_s, "s")

    for _ in range(4):
        press(app, key, text)

    assert isinstance(app.scene, NameEntry)


def test_confirming_the_name_does_not_start_a_game(app: App) -> None:
    end_game(app, 1000)
    press(app, pygame.K_s, "s")

    press(app, pygame.K_RETURN)
    app.step([], Keys(pygame.K_RETURN))

    assert isinstance(app.scene, Menu)


def test_escape_cancels_name_entry_without_saving(app: App) -> None:
    end_game(app, 1000)
    press(app, pygame.K_s, "s")

    press(app, pygame.K_ESCAPE)

    assert app.context.scores.entries[0].score == 999
