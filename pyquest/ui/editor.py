"""The code editor: typing, selection, clipboard, undo, automatic indentation and coloured code."""

import pygame

from pyquest import settings
from pyquest.ui import clipboard
from pyquest.ui.highlight import COLORS, highlight

INDENT = "    "
SELECTION = (78, 70, 128)
MOVES = (
    pygame.K_LEFT,
    pygame.K_RIGHT,
    pygame.K_UP,
    pygame.K_DOWN,
    pygame.K_HOME,
    pygame.K_END,
    pygame.K_PAGEUP,
    pygame.K_PAGEDOWN,
)


class Editor:
    """The text is a list of lines. A position is (row, column); anchor is the other end of a selection."""

    def __init__(self, text: str = ""):
        self.undo_steps, self.redo_steps, self.last_kind = [], [], ""
        self.painter = None  # the player's own highlighter from chapter 15, if switched on
        self.top, self.left, self.rows, self.columns = 0, 0, 20, 50
        self.set_text(text)

    # --- the text ----------------------------------------------------------
    def set_text(self, text: str) -> None:
        self.lines = text.replace("\t", INDENT).split("\n")
        self.row = self.column = 0
        self.anchor = None
        self.version = getattr(self, "version", 0) + 1

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    def remember(self, kind: str) -> None:
        """Store a step for undo. Letters typed one after another count as one step."""
        if kind != "type" or self.last_kind != "type":
            self.undo_steps.append((self.lines[:], self.row, self.column))
            del self.undo_steps[:-200]
        self.redo_steps.clear()
        self.last_kind = kind

    def restore(self, source: list, target: list) -> None:
        if source:
            target.append((self.lines[:], self.row, self.column))
            self.lines, self.row, self.column = source.pop()
            self.anchor, self.last_kind = None, ""
            self.version += 1

    # --- selection ----------------------------------------------------------
    def selection(self):
        """(start, end) of the selection in reading order, or None."""
        if self.anchor is None or self.anchor == (self.row, self.column):
            return None
        return tuple(sorted([self.anchor, (self.row, self.column)]))

    def selected_text(self) -> str:
        if not self.selection():
            return ""
        (r1, c1), (r2, c2) = self.selection()
        if r1 == r2:
            return self.lines[r1][c1:c2]
        return "\n".join([self.lines[r1][c1:], *self.lines[r1 + 1 : r2], self.lines[r2][:c2]])

    def delete_selection(self) -> bool:
        if not self.selection():
            self.anchor = None
            return False
        (r1, c1), (r2, c2) = self.selection()
        self.lines[r1 : r2 + 1] = [self.lines[r1][:c1] + self.lines[r2][c2:]]
        self.row, self.column, self.anchor = r1, c1, None
        return True

    # --- changes ------------------------------------------------------------
    def insert(self, text: str, kind: str = "paste") -> None:
        self.remember(kind)
        self.delete_selection()
        parts = text.replace("\t", INDENT).split("\n")
        line = self.lines[self.row]
        before, after = line[: self.column], line[self.column :]
        if len(parts) == 1:
            self.lines[self.row] = before + parts[0] + after
            self.column += len(parts[0])
        else:
            self.lines[self.row : self.row + 1] = [before + parts[0], *parts[1:-1], parts[-1] + after]
            self.row += len(parts) - 1
            self.column = len(parts[-1])
        self.version += 1

    def new_line(self) -> None:
        """Keep the indentation; add one level after a colon and remove one after return and friends."""
        before = self.lines[self.row][: self.column]
        spaces = before[: len(before) - len(before.lstrip())]
        words = before.split("#")[0].strip()
        if words.endswith((":", "(", "[", "{")):
            spaces += INDENT
        elif words.split(" ")[0] in ("return", "break", "continue", "pass", "raise"):
            spaces = spaces[: -len(INDENT)]
        self.insert("\n" + spaces, "line")

    def erase(self, forward: bool) -> None:
        self.remember("erase")
        if self.delete_selection():
            self.version += 1
            return
        line = self.lines[self.row]
        if forward:
            if self.column < len(line):
                self.lines[self.row] = line[: self.column] + line[self.column + 1 :]
            elif self.row + 1 < len(self.lines):
                self.lines[self.row] += self.lines.pop(self.row + 1)
        elif self.column:
            before = line[: self.column]
            count = (self.column - 1) % 4 + 1 if not before.strip() else 1  # a whole indent at once
            self.lines[self.row] = before[: self.column - count] + line[self.column :]
            self.column -= count
        elif self.row:
            self.column = len(self.lines[self.row - 1])
            self.lines[self.row - 1] += self.lines.pop(self.row)
            self.row -= 1
        self.version += 1

    def indent(self, back: bool) -> None:
        if not self.selection() and not back:
            self.insert(" " * (4 - self.column % 4), "indent")
            return
        self.remember("indent")
        first, last = (
            (self.selection()[0][0], self.selection()[1][0]) if self.selection() else (self.row,) * 2
        )
        for row in range(first, last + 1):
            line = self.lines[row]
            if back:
                line = line[min(4, len(line) - len(line.lstrip(" "))) :]
            elif line:
                line = INDENT + line
            change = len(line) - len(self.lines[row])
            self.lines[row] = line
            if row == self.row:
                self.column = max(0, self.column + change)
            if self.anchor and row == self.anchor[0]:
                self.anchor = (row, max(0, self.anchor[1] + change))
        self.version += 1

    def comment(self) -> None:
        """Put # in front of the selected lines, or remove it."""
        self.remember("comment")
        first, last = (
            (self.selection()[0][0], self.selection()[1][0]) if self.selection() else (self.row,) * 2
        )
        rows = [r for r in range(first, last + 1) if self.lines[r].strip()]
        off = bool(rows) and all(self.lines[r].lstrip().startswith("#") for r in rows)
        for row in rows:
            line = self.lines[row]
            pad = len(line) - len(line.lstrip())
            body = line[pad:]
            self.lines[row] = line[:pad] + (body[1:].removeprefix(" ") if off else "# " + body)
        self.column = min(self.column, len(self.lines[self.row]))
        if self.anchor:
            self.anchor = (self.anchor[0], min(self.anchor[1], len(self.lines[self.anchor[0]])))
        self.version += 1

    # --- moving -------------------------------------------------------------
    def move(self, key: int, ctrl: bool) -> None:
        line = self.lines[self.row]
        if key == pygame.K_LEFT:
            if self.column:
                self.column -= 1
                while (
                    ctrl
                    and self.column
                    and not (line[self.column - 1].isspace() and not line[self.column].isspace())
                ):
                    self.column -= 1
            elif self.row:
                self.row -= 1
                self.column = len(self.lines[self.row])
        elif key == pygame.K_RIGHT:
            if self.column < len(line):
                self.column += 1
                while (
                    ctrl
                    and self.column < len(line)
                    and not (line[self.column - 1].isspace() and not line[self.column].isspace())
                ):
                    self.column += 1
            elif self.row + 1 < len(self.lines):
                self.row, self.column = self.row + 1, 0
        elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            step = {pygame.K_UP: -1, pygame.K_DOWN: 1, pygame.K_PAGEUP: -self.rows + 1}.get(
                key, self.rows - 1
            )
            self.row = max(0, min(len(self.lines) - 1, self.row + step))
            self.column = min(self.column, len(self.lines[self.row]))
        elif key == pygame.K_HOME:
            if ctrl:
                self.row = 0
            pad = len(self.lines[self.row]) - len(self.lines[self.row].lstrip())
            self.column = 0 if ctrl or self.column == pad else pad
        elif key == pygame.K_END:
            if ctrl:
                self.row = len(self.lines) - 1
            self.column = len(self.lines[self.row])

    def handle(self, event) -> bool:
        """True when the event was used."""
        if event.type == pygame.TEXTINPUT:
            self.insert(event.text, "type")
            return True
        if event.type != pygame.KEYDOWN:
            return False
        mod = getattr(event, "mod", 0)
        ctrl, shift = mod & (pygame.KMOD_CTRL | pygame.KMOD_META), mod & pygame.KMOD_SHIFT
        if mod & pygame.KMOD_RALT:  # AltGr arrives as Ctrl+Alt: it types characters like [ and {
            ctrl = 0
        if event.key in MOVES:
            if shift and self.anchor is None:
                self.anchor = (self.row, self.column)
            elif not shift:
                self.anchor = None
            self.move(event.key, bool(ctrl))
            self.last_kind = ""
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.new_line()
        elif event.key == pygame.K_BACKSPACE:
            self.erase(False)
        elif event.key == pygame.K_DELETE:
            self.erase(True)
        elif event.key == pygame.K_TAB and not ctrl:
            self.indent(bool(shift))
        elif not ctrl:
            return False
        elif event.key == pygame.K_a:
            self.anchor, self.row = (0, 0), len(self.lines) - 1
            self.column = len(self.lines[-1])
        elif event.key in (pygame.K_c, pygame.K_x):
            if self.selection():
                clipboard.copy(self.selected_text())
                if event.key == pygame.K_x:
                    self.erase(True)
        elif event.key == pygame.K_v:
            self.insert(clipboard.paste())
        elif event.key == pygame.K_z and not shift:
            self.restore(self.undo_steps, self.redo_steps)
        elif event.key in (pygame.K_y, pygame.K_z):
            self.restore(self.redo_steps, self.undo_steps)
        elif event.key == pygame.K_d:
            self.remember("copy")
            self.lines.insert(self.row, self.lines[self.row])
            self.row += 1
            self.version += 1
        elif event.key in (pygame.K_HASH, pygame.K_SLASH, pygame.K_k):
            self.comment()
        else:
            return False
        return True

    def click(self, state, rect, point, size: float, select: bool = False) -> None:
        """Put the cursor where the mouse points."""
        rect = pygame.Rect(rect)
        char, step = state.char_width(size), size * 1.35
        if select and self.anchor is None:
            self.anchor = (self.row, self.column)
        elif not select:
            self.anchor = None
        self.row = max(0, min(len(self.lines) - 1, self.top + int((point[1] - rect.y) / step)))
        column = round((point[0] - rect.x) / char) - 4 + self.left
        self.column = max(0, min(len(self.lines[self.row]), column))

    # --- drawing ------------------------------------------------------------
    def draw(self, state, screen, rect, size: float = 8, active: bool = True, error_line: int = 0) -> None:
        """Draw line numbers, selection, code and cursor inside rect (canvas pixels)."""
        rect, view = pygame.Rect(rect), state.app.view
        char, step = state.char_width(size), size * 1.35
        self.rows = max(1, int(rect.h / step))
        self.columns = max(8, int(rect.w / char) - 5)
        self.top = max(min(self.top, self.row), self.row - self.rows + 1, 0)
        self.left = max(min(self.left, self.column), self.column - self.columns + 1, 0)
        font = state.app.fonts.text(size * view.scale)
        painted = highlight(self.text)
        if self.painter:
            painted = self.painter.colours(self.text) or painted
        height, chosen = round(step * view.scale), self.selection()
        for number in range(self.top, min(len(self.lines), self.top + self.rows)):
            y = view.to_screen((0, rect.y + (number - self.top) * step))[1]
            wrong = number + 1 == error_line
            label = font.render(f"{number + 1:>3}", True, settings.BAD if wrong else (92, 86, 122))
            screen.blit(label, (view.to_screen((rect.x, 0))[0], y))
            x0 = rect.x + 4 * char
            if chosen and chosen[0][0] <= number <= chosen[1][0]:
                start = chosen[0][1] if number == chosen[0][0] else 0
                end = chosen[1][1] if number == chosen[1][0] else len(self.lines[number]) + 1
                start, end = max(0, start - self.left), max(0, min(self.columns, end - self.left))
                left = view.to_screen((x0 + start * char, 0))[0]
                pygame.draw.rect(
                    screen, SELECTION, (left, y, view.to_screen((x0 + end * char, 0))[0] - left, height)
                )
            column = 0
            for piece, kind in painted[number] if number < len(painted) else ():
                visible = piece[max(0, self.left - column) : max(0, self.left + self.columns - column)]
                if visible:
                    x = x0 + max(0, column - self.left) * char
                    screen.blit(
                        font.render(visible, True, COLORS.get(kind, COLORS["plain"])),
                        (view.to_screen((x, 0))[0], y),
                    )
                column += len(piece)
            if active and number == self.row and int(state.app.time * 2) % 2 == 0:
                x = view.to_screen((x0 + (self.column - self.left) * char, 0))[0]
                pygame.draw.rect(screen, settings.ACCENT, (x, y, max(1, view.scale // 2), height))
