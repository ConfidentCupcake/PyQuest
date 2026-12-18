"""Guide 01: the main loop, the state stack and the first two screens."""
import pygame

from pyquest import settings
from pyquest.states.base import State
from pyquest.states.message import MessageState
from pyquest.states.title import TitleState


def key(code: int) -> pygame.event.Event:
    """A key press, as pygame would deliver it."""
    return pygame.event.Event(pygame.KEYDOWN, key=code)


class Recorder(State):
    """A test screen that remembers what the App gave it."""

    def __init__(self, app):
        super().__init__(app)
        self.events, self.times, self.draws = [], [], 0

    def handle(self, event):
        self.events.append(event)

    def update(self, dt):
        self.times.append(dt)

    def draw(self, screen):
        self.draws += 1


def test_only_the_top_state_is_active(app):
    bottom, top = Recorder(app), Recorder(app)
    app.push(bottom)
    app.push(top)
    app.frame([key(pygame.K_a)], 0.016)
    assert len(top.events) == 1 and top.times == [0.016] and top.draws == 1
    assert bottom.events == [] and bottom.times == [] and bottom.draws == 0


def test_long_frames_are_capped(app):
    state = Recorder(app)
    app.push(state)
    app.frame([], 2.5)
    assert state.times == [settings.MAX_FRAME_TIME]


def test_popping_the_last_state_ends_the_game(app):
    app.running = True
    app.push(Recorder(app))
    app.pop()
    assert app.states == [] and not app.running
    app.frame([key(pygame.K_a)], 0.016)      # nothing left to call; must not fail


def test_the_close_button_ends_the_game(app):
    app.running = True
    app.push(Recorder(app))
    app.frame([pygame.event.Event(pygame.QUIT)], 0.016)
    assert not app.running


def test_start_opens_a_message_and_esc_comes_back(app):
    app.running = True
    title = TitleState(app)
    app.push(title)
    app.frame([key(pygame.K_RETURN)], 0.016)           # "Start" is selected at first
    assert isinstance(app.states[-1], MessageState)
    app.frame([key(pygame.K_ESCAPE)], 0.016)
    assert app.states == [title] and app.running


def test_quit_in_the_menu_ends_the_game(app):
    app.running = True
    app.push(TitleState(app))
    app.frame([key(pygame.K_DOWN), key(pygame.K_KP_ENTER)], 0.016)
    assert not app.running


def test_title_animation_follows_the_time(app):
    title = TitleState(app)
    app.push(title)
    for _ in range(30):
        app.frame([], 0.02)
    assert abs(title.time - 0.6) < 1e-9


def test_title_screen_draws_the_title(app):
    app.push(TitleState(app))
    app.frame([], 0.016)
    accent = pygame.Color(settings.ACCENT)
    width = settings.WINDOW_SIZE[0]
    hits = sum(app.screen.get_at((x, y)) == accent for x in range(0, width, 2) for y in range(110, 190, 2))
    assert hits > 100