"""The main loop, the stack of screens, the title and the options."""

import pygame
from helpers import key, press

from pyquest import settings
from pyquest.states.base import State
from pyquest.states.map import MapState
from pyquest.states.options import OptionsState
from pyquest.states.title import TitleState


class Recorder(State):
    """A test screen that remembers what the App gave it."""

    def __init__(self, app):
        super().__init__(app)
        self.events, self.times, self.draws, self.closed = [], [], 0, False

    def handle(self, event):
        self.events.append(event)

    def update(self, dt):
        self.times.append(dt)

    def draw_world(self, world):
        self.draws += 1

    def close(self):
        self.closed = True


def test_only_the_top_state_is_active(app):
    bottom, top = Recorder(app), Recorder(app)
    app.push(bottom)
    app.push(top)
    app.frame([key(pygame.K_a)], 0.016)
    assert len(top.events) == 1 and top.times == [0.016] and top.draws == 1
    assert bottom.events == [] and bottom.times == [] and bottom.draws == 0


def test_an_overlay_keeps_the_screen_below_visible(app):
    bottom, top = Recorder(app), Recorder(app)
    top.opaque = False
    app.push(bottom)
    app.push(top)
    app.frame([], 0.016)
    assert bottom.draws == 1 and bottom.times == []


def test_a_very_long_frame_is_shortened(app):
    state = Recorder(app)
    app.push(state)
    app.frame([], 5.0)
    assert state.times == [settings.MAX_FRAME_TIME]


def test_closing_the_last_screen_ends_the_game(app):
    state = Recorder(app)
    app.push(state)
    app.pop()
    app.frame([], 0.016)
    assert state.closed and not app.running


def test_the_title_leads_to_the_map_and_the_options(app):
    app.push(TitleState(app))
    press(app, *[pygame.K_DOWN] * 3, pygame.K_RETURN)
    assert isinstance(app.states[-1], OptionsState)
    press(app, pygame.K_ESCAPE, *[pygame.K_UP] * 3, pygame.K_RETURN)
    assert isinstance(app.states[-1], MapState)


def test_the_language_changes_at_once(app):
    app.push(OptionsState(app))
    before = app.texts.t("settings")
    press(app, pygame.K_RIGHT)
    assert app.texts.t("settings") != before
    press(app, pygame.K_RIGHT)
    assert app.texts.t("settings") == before


def test_every_window_size_works(app):
    for size in ((480, 270), (1000, 700), (1920, 1080), (300, 200)):
        app.screen = pygame.display.set_mode(size)
        app.states = []
        app.push(TitleState(app))
        app.frame([], 0.016)
