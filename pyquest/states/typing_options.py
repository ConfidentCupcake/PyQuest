"""The settings of the typing test. Every change is visible at once, because the screen uses it too."""

import pygame

from pyquest.states.base import WIDTH
from pyquest.states.typing_base import CARETS, WORD_SIZES, TypingScreen
from pyquest.ui.menu import Menu
from pyquest.ui.themes import THEMES

GHOSTS = ("off", "own", "best")  # who the second cursor belongs to
CHOICES = {"theme": tuple(THEMES), "caret": CARETS, "size": tuple(WORD_SIZES), "ghost": GHOSTS}
SAMPLE = "one small step"  # the first letters are typed, one of them wrong
CHIP = (67, 15)  # a theme in the list at the bottom


class TypingOptions(TypingScreen):
    ROWS = ("theme", "caret", "size", "live", "clicks", "smooth", "strict", "ghost")
    key_repeat = True

    def __init__(self, app):
        super().__init__(app)
        self.menu = Menu(len(self.ROWS))

    def close(self):
        self.app.save.write()

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE, pygame.K_F2, pygame.K_TAB):
            self.sound("back")
            self.app.pop()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.chips():
                if rect.collidepoint(self.app.view.to_world(event.pos)):
                    self.options["theme"] = name
                    self.sound("switch")
        if self.menu.handle(self, event) or self.pressed(event, pygame.K_RIGHT, pygame.K_d):
            self.change(1)
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a):
            self.change(-1)

    def change(self, step: int) -> None:
        row = self.ROWS[self.menu.selected]
        if row in CHOICES:
            names = CHOICES[row]
            place = names.index(self.options[row]) if self.options[row] in names else 0
            self.options[row] = names[(place + step) % len(names)]
        else:
            self.options[row] = not self.options[row]
        self.sound("switch")

    def value(self, row: str) -> str:
        value = self.options[row]
        if isinstance(value, bool):
            return self.t("on" if value else "off")
        return value if row == "theme" else self.t(f"typing_{row}_{value}")

    def chips(self) -> list[tuple[str, pygame.Rect]]:
        """The place of every theme in the list."""
        width, height = CHIP
        left = (WIDTH - 6 * width - 5 * 5) // 2
        return [
            (name, pygame.Rect(left + i % 6 * (width + 5), 198 + i // 6 * (height + 5), width, height))
            for i, name in enumerate(THEMES)
        ]

    # --- drawing --------------------------------------------------------------
    def draw_screen(self, screen):
        view, theme = self.app.view, self.theme
        screen.fill(theme.back)
        self.draw_header(screen)
        for row, name in enumerate(self.ROWS):
            rect = self.menu.rects[row] = pygame.Rect(90, 36 + row * 15, 300, 14)
            chosen = row == self.menu.selected
            pygame.draw.rect(
                screen,
                theme.focus if chosen else theme.pill,
                view.rect_to_screen(rect),
                border_radius=3 * view.scale,
            )
            self.text(screen, self.t(f"typing_{name}"), 8, theme.soft, midleft=(rect.x + 8, rect.centery))
            value = f"‹ {self.value(name)} ›" if chosen else self.value(name)
            self.text(screen, value, 8, theme.bright, midright=(rect.right - 8, rect.centery))
        self.draw_sample(screen)
        for name, rect in self.chips():
            other = THEMES[name]
            box = view.rect_to_screen(rect)
            pygame.draw.rect(screen, other.back, box, border_radius=3 * view.scale)
            edge = theme.bright if name == self.options["theme"] else theme.quiet
            pygame.draw.rect(screen, edge, box, max(1, view.scale // 2), 3 * view.scale)
            self.text(screen, name, 7, other.soft, midleft=(rect.x + 6, rect.centery))
            pygame.draw.circle(
                screen, other.bright, view.to_screen((rect.right - 8, rect.centery)), 2 * view.scale
            )
        self.draw_keys(screen, [("← →", "typing_change"), ("esc", "typing_leave")])

    def draw_sample(self, screen) -> None:
        """A few letters that show the colours, the cursor and the size."""
        size, theme = self.word_size, self.theme
        char = self.char_width(size)
        for i, letter in enumerate(SAMPLE):
            color = theme.soft if i >= 7 else theme.wrong if i == 5 else theme.bright
            x = WIDTH / 2 + (i - len(SAMPLE) / 2) * char
            self.letter(screen, letter, size, color, x, 172, i == 7)
