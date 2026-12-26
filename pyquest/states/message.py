"""A small window with a heading and a text. Enter or Esc closes it."""

import pygame

from pyquest import settings
from pyquest.states.base import WIDTH, State
from pyquest.ui.panel import draw_panel


class MessageState(State):
    opaque = False

    def __init__(self, app, heading: str, text: str):
        super().__init__(app)
        self.title, self.body = heading, text

    def handle(self, event):
        if (
            self.is_enter(event)
            or self.pressed(event, pygame.K_ESCAPE)
            or event.type == pygame.MOUSEBUTTONDOWN
        ):
            self.sound("back")
            self.app.pop()

    def draw_world(self, world):
        draw_panel(world, (90, 80, 300, 100))
        self.heading(self.title, 12, center=(WIDTH // 2, 98))

    def draw_screen(self, screen):
        self.rich(screen, self.body, (104, 114, 272, 46), 8)
        self.text(screen, "Enter", 7, settings.DIM, center=(WIDTH // 2, 170))
