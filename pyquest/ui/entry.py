"""Typed input for answers and for the console. An answer may have several lines (Shift+Enter)."""

import pygame

from pyquest.ui import clipboard


class Entry:
    SHOWN = 5  # so many lines are visible at once

    def __init__(self, text: str = "", limit: int = 300, multiline: bool = False, secret=False):
        self.text, self.cursor, self.limit, self.multiline = text, len(text), limit, multiline
        self.secret = secret  # a password: show stars instead of the letters

    def clear(self) -> str:
        """Empty the entry and return what was in it."""
        text, self.text, self.cursor = self.text, "", 0
        return text

    def insert(self, text: str) -> None:
        text = text.replace("\r\n", "\n")
        if not self.multiline:
            text = text.replace("\n", " ")
        text = text[: self.limit - len(self.text)]
        self.text = self.text[: self.cursor] + text + self.text[self.cursor :]
        self.cursor += len(text)

    @property
    def lines(self) -> list[str]:
        return self.text.split("\n")

    @property
    def rows(self) -> int:
        """How many lines the box has to show."""
        return min(self.SHOWN, len(self.lines))

    @property
    def place(self) -> tuple[int, int]:
        """The cursor as (row, column)."""
        before = self.text[: self.cursor].split("\n")
        return len(before) - 1, len(before[-1])

    def go_to(self, row: int, column: int) -> None:
        lines = self.lines
        self.cursor = sum(len(line) + 1 for line in lines[:row]) + min(column, len(lines[row]))

    def handle(self, event) -> bool:
        """True when the event was used. A plain Enter is never used: it sends the answer."""
        if event.type == pygame.TEXTINPUT:
            self.insert(event.text)
            return True
        if event.type != pygame.KEYDOWN:
            return False
        mod = getattr(event, "mod", 0)
        ctrl = mod & (pygame.KMOD_CTRL | pygame.KMOD_META)
        (row, column), count = self.place, len(self.lines)
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and mod & pygame.KMOD_SHIFT and self.multiline:
            self.insert("\n")
        elif event.key == pygame.K_BACKSPACE and self.cursor:
            self.text = self.text[: self.cursor - 1] + self.text[self.cursor :]
            self.cursor -= 1
        elif event.key == pygame.K_DELETE:
            self.text = self.text[: self.cursor] + self.text[self.cursor + 1 :]
        elif event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.text), self.cursor + 1)
        elif event.key == pygame.K_UP and row > 0:
            self.go_to(row - 1, column)
        elif event.key == pygame.K_DOWN and row < count - 1:
            self.go_to(row + 1, column)
        elif event.key == pygame.K_HOME:
            self.go_to(row, 0)
        elif event.key == pygame.K_END:
            self.go_to(row, len(self.lines[row]))
        elif ctrl and event.key == pygame.K_v:
            self.insert(clipboard.paste())
        else:
            return False
        return True

    def draw(self, state, screen, rect, size: float = 8, prompt: str = ">>> ", color=None) -> None:
        """Draw the visible lines inside rect. Long lines scroll so that the cursor stays visible."""
        rect = pygame.Rect(rect)
        char, step = state.char_width(size), rect.h / self.rows
        room = max(1, int(rect.w / char) - len(prompt) - 1)
        cursor_row, column = self.place
        first = max(0, cursor_row - self.rows + 1)
        for number, line in enumerate(self.lines[first : first + self.rows]):
            row, y = first + number, rect.y + (number + 0.5) * step
            start = max(0, column - room) if row == cursor_row else 0
            shown = prompt if row == 0 else "... ".rjust(len(prompt))
            state.text(screen, shown, size, (255, 204, 92), midleft=(rect.x, y))
            x = rect.x + len(prompt) * char
            line = "*" * len(line) if self.secret else line
            state.text(screen, line[start : start + room + 1], size, color or (236, 236, 244), midleft=(x, y))
            if row == cursor_row and int(state.app.time * 2) % 2 == 0:
                place = state.app.view.rect_to_screen((round(x), round(y - size * 0.6), 1, round(size * 1.2)))
                place.x = state.app.view.to_screen((x + (column - start) * char, 0))[0]
                pygame.draw.rect(screen, (255, 204, 92), place)
