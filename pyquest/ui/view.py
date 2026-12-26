"""Where the pixel canvas sits in the window."""

import pygame

from pyquest import settings


class View:
    """The canvas, enlarged by the biggest whole number that fits the window, and centred.

    Whatever the canvas does not cover stays in the colour settings.BARS.
    """

    def __init__(self, window_size):
        world_w, world_h = settings.WORLD_SIZE
        window_w, window_h = window_size
        self.scale = max(1, min(window_w // world_w, window_h // world_h))
        self.rect = pygame.Rect(0, 0, world_w * self.scale, world_h * self.scale)
        self.rect.center = (window_w // 2, window_h // 2)

    def to_screen(self, point) -> tuple[int, int]:
        """The window position of a point given in canvas pixels."""
        x, y = point
        return self.rect.x + round(x * self.scale), self.rect.y + round(y * self.scale)

    def to_world(self, point) -> tuple[float, float]:
        """The canvas position of a window point, such as the mouse."""
        x, y = point
        return (x - self.rect.x) / self.scale, (y - self.rect.y) / self.scale

    def rect_to_screen(self, rect) -> pygame.Rect:
        rect = pygame.Rect(rect)
        return pygame.Rect(self.to_screen(rect.topleft), (rect.w * self.scale, rect.h * self.scale))
