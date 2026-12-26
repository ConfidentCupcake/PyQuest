"""The base class of every screen."""

import pygame

from pyquest import settings
from pyquest.ui.highlight import COLORS, highlight
from pyquest.ui.rich import draw_rich
from pyquest.ui.text import screen_text

# Both Enter keys: the main one and the one on the number pad
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
WIDTH, HEIGHT = settings.WORLD_SIZE


class State:
    """One screen of the game: the title, the map, a lesson, a drill.

    The App keeps the screens on a stack. Only the top one gets events and updates. A state with
    opaque = False is an overlay: the screen below stays visible behind it.
    """

    opaque = True
    key_repeat = False  # True: a held key sends more key presses (menus, editors)
    has_glossary = False  # True: F8 opens the glossary here
    music = None  # a track name, or None to keep the current one

    def __init__(self, app):
        self.app = app

    def enter(self) -> None:
        """Called whenever this screen becomes the active one, also after an overlay closed."""

    def close(self) -> None:
        """Called once when the screen leaves the stack: stop programs, save files."""

    def handle(self, event: pygame.event.Event) -> None:
        """React to one event, such as a key press. Called before update()."""

    def update(self, dt: float) -> None:
        """Move things on. dt is the time since the last frame, in seconds."""

    def draw_world(self, world: pygame.Surface) -> None:
        """Draw the pixel layer on the 480 x 270 canvas. The App enlarges it afterwards."""

    def draw_screen(self, screen: pygame.Surface) -> None:
        """Draw sharp text on top of the enlarged canvas."""

    def glossary_words(self) -> list[dict]:
        """The words of the glossary that matter on this screen. They come first in its list."""
        return []

    # --- shortcuts that every screen needs ---------------------------------
    def t(self, key: str, **values) -> str:
        return self.app.texts.t(key, **values)

    def pick(self, pair) -> str:
        return self.app.texts.pick(pair)

    def sound(self, name: str) -> None:
        self.app.audio.play(name)

    def heading(self, text: str, size: float = 12, color=settings.ACCENT, **position) -> pygame.Rect:
        """A bold heading. Call it in draw_world: the App writes it sharply on top of the pixel layer.

        Returns its place in canvas pixels, which menus use for the mouse.
        """
        scale = self.app.view.scale
        width, height = self.app.fonts.bold(size * scale).size(text)
        rect = pygame.Rect(0, 0, round(width / scale), round(height / scale))
        for name, point in position.items():
            setattr(rect, name, [round(n) for n in point])
        self.app.headings.append((text, size, color, position))
        return rect

    def text(self, screen, text: str, size: float = 8, color=settings.TEXT, **position) -> pygame.Rect:
        return screen_text(screen, self.app.view, self.app.fonts, text, size, color, **position)

    def rich(
        self, screen, text: str, rect, size: float = 8, color=settings.TEXT, scroll: float = 0, links=None
    ) -> float:
        return draw_rich(self.app, screen, text, rect, size, color, scroll, links)

    def code(self, screen, code: str, topleft, size: float = 8, step: float = 1.35, mark: int = -1) -> None:
        """Coloured code. mark is the index of a line to put a bar behind."""
        view, x0, y0 = self.app.view, topleft[0], topleft[1]
        font = self.app.fonts.text(size * view.scale)
        char = self.char_width(size)
        for number, line in enumerate(highlight(code)):
            y = y0 + number * size * step
            if number == mark:
                bar = view.rect_to_screen((x0 - 4, 0, 4, 1))
                pygame.draw.rect(
                    screen,
                    settings.ACCENT,
                    (bar.x, view.to_screen((0, y))[1], view.scale * 2, round(size * step * view.scale)),
                )
            column = 0
            for piece, kind in line:
                screen.blit(font.render(piece, True, COLORS[kind]), view.to_screen((x0 + column * char, y)))
                column += len(piece)

    def char_width(self, size: float) -> float:
        """The width of one character, in canvas pixels."""
        return self.app.fonts.text(size * self.app.view.scale).size("M" * 20)[0] / 20 / self.app.view.scale

    def code_size(self, code: str, width: float, height: float, most: float = 8.5) -> float:
        """The largest text size at which this code fits into a box."""
        lines = code.split("\n")
        longest = max(map(len, lines)) or 1
        size = min(most, height / len(lines) / 1.35)
        while size > 4 and longest * self.char_width(size) > width:  # fonts only have whole pixel sizes
            size -= 0.25
        return size

    def strip(
        self, screen, text: str, y: float, size: float = 7, color=settings.DIM, x: float = WIDTH / 2
    ) -> None:
        """A centred line on a dark strip, readable in front of any scenery."""
        view = self.app.view
        width = len(text) * self.char_width(size) + 12
        box = view.rect_to_screen((x - width / 2, y - size * 0.8, width, size * 1.72))
        pygame.draw.rect(screen, settings.PANEL_DARK, box, border_radius=2 * view.scale)
        self.text(screen, text, size, color, center=(x, y))

    def footer(self, screen, text: str) -> None:
        self.strip(screen, text, HEIGHT - 8)

    def banner(self, world) -> None:
        """A dark strip at the top, so that headings are readable in front of any scenery."""
        pygame.draw.rect(world, settings.PANEL_DARK, (0, 0, WIDTH, 23))
        pygame.draw.line(world, settings.PANEL_EDGE, (0, 23), (WIDTH, 23))

    def pressed(self, event, *keys) -> bool:
        return event.type == pygame.KEYDOWN and event.key in keys

    def is_enter(self, event) -> bool:
        return self.pressed(event, *ENTER_KEYS)
