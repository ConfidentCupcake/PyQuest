"""The title screen: the game's name and a small menu."""
import math

import pygame

from pyquest import settings
from pyquest.states.base import ENTER_KEYS, State
from pyquest.states.message import MessageState
from pyquest.ui.text import draw_text


class TitleState(State):
    ITEMS = ("Start", "Quit")

    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 40)
        self.small = pygame.font.Font(None, 26)
        self.selected = 0
        self.time = 0.0          # seconds since the screen opened; drives the animation

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.ITEMS)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.ITEMS)
        elif event.key in ENTER_KEYS:
            self.choose(self.ITEMS[self.selected])
        elif event.key == pygame.K_ESCAPE:
            self.app.quit()

    def choose(self, item: str) -> None:
        if item == "Start":
            self.app.push(MessageState(self.app, "Start", "The town map arrives in guide 05."))
        else:
            self.app.quit()

    def update(self, dt):
        self.time += dt

    def draw(self, screen):
        screen.fill(settings.BACKGROUND)
        center_x = screen.get_width() // 2
        bob = math.sin(self.time * 2) * 6        # the title floats 6 pixels up and down
        draw_text(screen, self.title_font, settings.TITLE, settings.ACCENT, center=(center_x, 150 + bob))
        draw_text(screen, self.small, "Learn Python by playing", settings.DIM, center=(center_x, 215))
        for row, item in enumerate(self.ITEMS):
            chosen = row == self.selected
            label = f"> {item} <" if chosen else item
            draw_text(screen, self.font, label, settings.TEXT if chosen else settings.DIM,
                      center=(center_x, 320 + row * 50))
        draw_text(screen, self.small, "Up/Down: choose    Enter: confirm    Esc: quit", settings.DIM,
                  midbottom=(center_x, screen.get_height() - 20))