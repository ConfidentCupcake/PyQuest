"""Loading each font once."""

import pygame

from pyquest import settings


class Fonts:
    """Loads every font file at every size the first time it is asked for, then keeps it.

    The App owns one Fonts object. A Font stops working when pygame shuts down, so the
    fonts must live exactly as long as the App, not in a global variable.
    """

    def __init__(self):
        self.loaded = {}
        self.text_path = settings.TEXT_FONT if settings.TEXT_FONT.exists() else None
        self.bold_path = settings.BOLD_FONT if settings.BOLD_FONT.exists() else None
        for name in settings.TEXT_FONT_FALLBACKS:
            self.text_path = self.text_path or pygame.font.match_font(name)
            self.bold_path = self.bold_path or pygame.font.match_font(name, bold=True)

    def get(self, path, size: int) -> pygame.font.Font:
        """The font from the file at path (None: pygame's built-in font), size pixels high."""
        key = (path, size)
        if key not in self.loaded:
            self.loaded[key] = pygame.font.Font(path, size)
        return self.loaded[key]

    def text(self, size: float) -> pygame.font.Font:
        """The font for lessons and code, at a size in window pixels."""
        return self.get(self.text_path, max(6, round(size)))

    def bold(self, size: float) -> pygame.font.Font:
        """The font for headings."""
        return self.get(self.bold_path or self.text_path, max(6, round(size)))

    def pixel(self, size: int) -> pygame.font.Font:
        return self.get(settings.PIXEL_FONT, size)
