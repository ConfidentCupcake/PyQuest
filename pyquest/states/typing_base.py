"""What the screens of the typing test share: colours, letters, the head and the key hints."""

import pygame

from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.ui import themes

CARETS = ("block", "line", "underline", "outline")
WORD_SIZES = {"small": 13, "normal": 16, "large": 20}
CODE_SIZES = {"small": 9, "normal": 10.5, "large": 12}


class TypingScreen(State):
    """These screens cover the whole window with the colours of the chosen theme."""

    def __init__(self, app):
        super().__init__(app)
        self.options, self.glyphs = app.save["typing"], {}

    @property
    def theme(self) -> themes.Theme:
        return themes.find(self.options["theme"])

    @property
    def word_size(self) -> float:
        return WORD_SIZES.get(self.options["size"], 16)

    @property
    def code_size_now(self) -> float:
        return CODE_SIZES.get(self.options["size"], 10.5)

    @property
    def code_step(self) -> float:
        """The height of one line of code."""
        return self.code_size_now * 1.52

    def draw_world(self, world):
        world.fill(self.theme.back)

    def glyph(self, char: str, size: float, color) -> pygame.Surface:
        key = (char, round(size * self.app.view.scale), color)
        if key not in self.glyphs:
            self.glyphs[key] = self.app.fonts.text(key[1]).render(char, True, color)
        return self.glyphs[key]

    def letter(self, screen, char: str, size: float, color, x: float, y: float, caret: bool) -> None:
        """One letter with its left edge at x and its middle at y, and the cursor if it is there."""
        view, theme = self.app.view, self.theme
        if caret:
            box = view.rect_to_screen((0, y - size * 0.62, 1, size * 1.24))
            box.x, box.w = view.to_screen((x, 0))[0], round(self.char_width(size) * view.scale)
            style, thin = self.options["caret"], max(1, round(size / 12 * view.scale))
            if style == "line":
                pygame.draw.rect(screen, theme.bright, (box.x - thin, box.y, thin, box.h))
            elif style == "underline":
                pygame.draw.rect(screen, theme.bright, (box.x, box.bottom - thin, box.w, thin))
            elif style == "outline":
                pygame.draw.rect(screen, theme.bright, box.inflate(thin, 0), max(1, thin // 2), view.scale)
            else:
                pygame.draw.rect(screen, theme.bright, box, border_radius=view.scale)
                color = (theme.caret or theme.back) if color in (theme.bright, theme.soft) else color
        if char != " ":
            image = self.glyph(char, size, color)
            left, middle = view.to_screen((x, y))
            screen.blit(image, (left, middle - image.get_height() // 2))

    def draw_header(self, screen) -> None:
        self.keyboard(screen, 26, 11)
        self.text(screen, "snake see", 5, self.theme.soft, topleft=(46, 5))
        self.text(screen, "typequest", 12, self.theme.bright, midleft=(45, 17))
        level = str(self.app.save.level)
        badge = self.text(screen, level, 7, self.theme.back, midright=(456, 16))
        pygame.draw.rect(screen, self.theme.quiet, badge.inflate(10, 2), border_radius=3)
        self.text(screen, level, 7, self.theme.back, midright=(456, 16))
        x = self.app.view.to_world(badge.topleft)[0] - 6
        self.text(screen, self.t("level", level="").strip(), 7, self.theme.quiet, midright=(x, 16))

    def keyboard(self, screen, x: int, y: int) -> None:
        """A small keyboard as the sign of this screen."""
        view = self.app.view
        pygame.draw.rect(
            screen, self.theme.bright, view.rect_to_screen((x, y, 16, 11)), view.scale, 2 * view.scale
        )
        for i in range(4):
            pygame.draw.rect(screen, self.theme.bright, view.rect_to_screen((x + 3 + i * 3, y + 3, 1, 1)))
        pygame.draw.rect(screen, self.theme.bright, view.rect_to_screen((x + 4, y + 7, 8, 1)))

    def draw_keys(self, screen, keys: list[tuple[str, str]]) -> None:
        """The hints at the bottom: the name of a key in a small box, then what it does."""
        view, char = self.app.view, self.char_width(7)
        widths = [(len(key) + len(self.t(text)) + 3) * char + 6 for key, text in keys]
        x = (WIDTH - sum(widths) - 14 * (len(keys) - 1)) / 2
        for (key, text), width in zip(keys, widths, strict=True):
            box = pygame.Rect(round(x), HEIGHT - 20, round(len(key) * char + 6), 11)
            pygame.draw.rect(screen, self.theme.soft, view.rect_to_screen(box), border_radius=2 * view.scale)
            self.text(screen, key, 7, self.theme.back, center=box.center)
            self.text(
                screen, f"- {self.t(text)}", 7, self.theme.soft, midleft=(box.right + char, box.centery)
            )
            x += width + 14
