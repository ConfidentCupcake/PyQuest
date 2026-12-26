"""Shared test setup. pytest reads this file before it imports any test module."""

import os

import pytest

# Tests never open a real window and never make a sound: SDL's "dummy" drivers work in memory only.
# SDL reads this when the display starts, so it has to be set before any test runs.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


@pytest.fixture(params=["en", "de"])
def language(request):
    return request.param


@pytest.fixture
def app(tmp_path):
    """A game whose window, save file and projects exist only for one test."""
    import pygame

    from pyquest.app import App
    from pyquest.save import Save

    game = App(Save(path=None), tmp_path)
    from pyquest.states.coach import TUTORIALS
    from pyquest.story import SCENES

    game.save["name"] = "Test"  # nobody is asked for a name
    game.save["tutorials"] = list(TUTORIALS)  # tests start the games directly
    game.save["placement"] = "no"  # nobody is asked what they know
    game.save["look"] = "Boy"  # nobody has to choose an outfit
    game.save["story"] = [scene["when"] for scene in SCENES]  # no scene comes in between
    game.running = True
    yield game
    while game.states:
        game.states.pop().close()
    pygame.quit()


@pytest.fixture(scope="session")
def course():
    from pyquest.content import Course

    return Course()


@pytest.fixture(autouse=True)
def no_real_project(monkeypatch):
    """Tests never talk to the Firebase project in online/config.json."""
    monkeypatch.setattr("pyquest.app.load_config", dict)
