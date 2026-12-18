"""A screen with a heading one line of text, Enter or goes back."""
import pygame

from pyquest import settings
from pyquest.states.base import ENTER_KEYS, State
from pyquest.ui.text import draw_text


class MessageState(State):
    def __init__(self, app, heading: str, text: str):
        super().__init__(app)
        self.heading, self.text = heading, text
        self.heading_font = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 26)
        
    def handle(self, event):
        if event.type == pygame.KEYDOWN and (event.key in ENTER_KEYS or event.key == pygame.K_ESCAPE):
            self.app.pop()

    def draw(self, screen):
        screen.fill(settings.BACKGROUND)
        center_x = screen.get_width() // 2
        draw_text(screen, self.heading_font, self.heading, settings.ACCENT, center=(center_x, 200))
        draw_text(screen, self.font, self.text, settings.TEXT, center=(center_x, 270))
        draw_text(screen, self.small, "Enter or Esc: back", settings.DIM,
                  midbottom=(center_x, screen.get_height() - 20))