"""Watch a program run, one line at a time, forwards and backwards."""

import json
import tempfile

import pygame

from pyquest import settings
from pyquest.games.story import changes, tell
from pyquest.runner.checks import Messages
from pyquest.runner.python import HERE, command, find_python
from pyquest.states.base import State
from pyquest.ui.panel import draw_bar, draw_panel

CODE = pygame.Rect(6, 27, 256, 183)
VALUES = pygame.Rect(266, 27, 208, 122)
OUTPUT = pygame.Rect(266, 153, 208, 57)
STORY = pygame.Rect(6, 214, 468, 38)
SIZE = 7.5
STEP = SIZE * 1.4


class WatchState(State):
    """code is a whole program. inputs are the lines that input() receives, one after another."""

    key_repeat = True
    has_glossary = True

    def __init__(self, app, code: str, inputs=(), folder=None, name: str = "main.py"):
        super().__init__(app)
        self.code_text, self.name = code.rstrip("\n"), name
        self.steps, self.out, self.error, self.cut = [], "", "", False
        self.number, self.playing, self.clock, self.trouble = 0, False, 0.0, ""
        job = json.dumps({"code": code, "inputs": list(inputs), "name": name})
        python = find_python(app.save.options["python"])
        folder = folder or tempfile.gettempdir()
        self.messages = Messages(command(python, HERE / "steps.py"), folder, 8, job)

    def close(self):
        if self.messages:
            self.messages.process.stop()

    @property
    def step(self) -> dict | None:
        return self.steps[self.number] if self.steps else None

    def glossary_words(self):
        line = self.step["line"] if self.step else 0
        return self.app.glossary.words_in([], [self.code_text.split("\n")[line - 1]] if line else [])

    # --- input -------------------------------------------------------------------
    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE, pygame.K_F9):
            self.sound("back")
            self.app.pop()
        elif not self.steps:
            return
        elif self.pressed(event, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_d, pygame.K_s) or self.is_enter(
            event
        ):
            self.playing = False
            self.go(1)
        elif self.pressed(event, pygame.K_LEFT, pygame.K_UP, pygame.K_BACKSPACE, pygame.K_a, pygame.K_w):
            self.playing = False
            self.go(-1)
        elif self.pressed(event, pygame.K_HOME, pygame.K_END):
            self.playing = False
            self.number = 0 if event.key == pygame.K_HOME else len(self.steps) - 1
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE):
            self.playing, self.clock = not self.playing, 0.0
            if self.playing and self.number == len(self.steps) - 1:
                self.number = 0
            self.sound("switch")

    def go(self, step: int) -> None:
        place = max(0, min(len(self.steps) - 1, self.number + step))
        if place != self.number:
            self.number = place
            self.sound("move")

    def update(self, dt):
        if self.messages:
            ended = not self.messages.running
            for answer in self.messages.poll():
                self.steps, self.out = answer["steps"], answer["out"]
                self.error, self.cut = answer["error"], answer["cut"]
            if self.steps or ended:
                if not self.steps:
                    self.trouble = self.t("watch_too_long")
                self.messages.process.stop()
                self.messages = None
        if self.playing:
            self.clock += dt
            if self.clock > 0.9:
                self.clock = 0.0
                self.go(1)
                self.playing = self.number < len(self.steps) - 1

    # --- drawing ------------------------------------------------------------------
    def rows(self) -> list[tuple[str, str, bool]]:
        """The lines of the box with the variables: (kind, text, is it new)."""
        now, found = self.step["frames"], []
        before = self.steps[self.number - 1]["frames"] if self.number else []
        for depth, (label, values) in enumerate(now):
            same = depth < len(before) and before[depth][0] == label
            old = before[depth][1] if same else {}
            fresh = changes(old, values) if self.number else []
            if label or len(now) > 1:
                found.append(("frame", label or self.t("watch_program"), False))
            found += [("value", f"{name} = {value}", name in fresh) for name, value in values.items()]
        return found

    def visible(self) -> list:
        """The newest rows, if there is not enough room for all of them."""
        rows, room = self.rows(), int((VALUES.h - 20) / STEP)
        if len(rows) <= room:
            return rows
        fresh = max((i for i, row in enumerate(rows) if row[2]), default=len(rows) - 1)
        start = max(0, min(len(rows) - room, fresh - room + 2))
        return rows[start : start + room]

    def first_line(self) -> int:
        """The first line of code in view, so that the current one is never at the very edge."""
        lines, room = self.code_text.count("\n") + 1, int((CODE.h - 10) / STEP)
        line = (self.step["line"] if self.step else 1) or lines
        return max(0, min(lines - room, line - room // 2 - 1)) if lines > room else 0

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("town"), (0, 0))
        self.banner(world)
        self.heading(self.t("watch_title"), 12, midleft=(8, 11))
        for rect in (CODE, VALUES, OUTPUT, STORY):
            draw_panel(world, rect, settings.PANEL_DARK if rect in (CODE, OUTPUT) else settings.PANEL)
        if not self.steps:
            return
        draw_bar(world, (330, 9, 140, 6), self.number / max(1, len(self.steps) - 1))
        first = self.first_line()
        before = self.steps[self.number - 1]["line"] if self.number else 0
        for line, color in ((before, (60, 54, 88)), (self.step["line"], (92, 78, 60))):
            y = CODE.y + 6 + (line - 1 - first) * STEP
            if line and CODE.y < y < CODE.bottom - 8:
                pygame.draw.rect(world, color, (CODE.x + 3, y - 1, CODE.w - 6, STEP), border_radius=1)
        for row, (_, _, fresh) in enumerate(self.visible()):
            if fresh:
                place = (VALUES.x + 4, VALUES.y + 16 + row * STEP, VALUES.w - 8, STEP)
                pygame.draw.rect(world, (52, 84, 74), place, border_radius=1)

    def draw_screen(self, screen):
        lines, first = self.code_text.split("\n"), self.first_line()
        shown = lines[first : first + int((CODE.h - 10) / STEP)]
        size = self.code_size("\n".join(shown), CODE.w - 34, 10**6, SIZE)
        self.code(screen, "\n".join(shown), (CODE.x + 26, CODE.y + 6), size, step=STEP / size)
        for row in range(len(shown)):
            line = first + row + 1
            here = self.step and line == self.step["line"]
            place = (CODE.x + 21, CODE.y + 6 + row * STEP)
            color = settings.ACCENT if here else settings.DIM
            self.text(screen, f"▶{line}" if here else str(line), 6.5, color, topright=place)
        self.text(screen, self.t("watch_values"), 8, settings.ACCENT, topleft=(VALUES.x + 7, VALUES.y + 4))
        self.text(screen, self.t("output"), 8, settings.ACCENT, topleft=(OUTPUT.x + 7, OUTPUT.y + 4))
        self.footer(screen, self.t("watch_help"))
        if not self.steps:
            self.rich(screen, self.trouble or self.t("running"), STORY.inflate(-16, -10), 8)
            return
        room = int((VALUES.w - 16) / self.char_width(SIZE))
        for row, (kind, text, fresh) in enumerate(self.visible()):
            color = settings.INFO if kind == "frame" else settings.GOOD if fresh else settings.TEXT
            text = text if len(text) <= room else text[: room - 1] + "…"
            self.text(screen, text, SIZE, color, topleft=(VALUES.x + 8, VALUES.y + 16 + row * STEP))
        room = int((OUTPUT.w - 16) / self.char_width(SIZE))
        printed = self.out[: self.step["out"]].rstrip("\n").split("\n")[-4:]
        for row, line in enumerate(printed):
            self.text(screen, line[:room], SIZE, topleft=(OUTPUT.x + 8, OUTPUT.y + 15 + row * STEP))
        self.rich(screen, self.story(), STORY.inflate(-16, -8), 8)
        count = self.t("watch_step", number=self.number + 1, all=len(self.steps))
        self.text(screen, count, 7, settings.DIM, midright=(322, 12))

    def story(self) -> str:
        """What the last line did, and which line comes next."""
        parts = []
        for key, values in tell(self.steps, self.number, self.code_text, self.out, self.error):
            values = {name: str(value).replace("`", "'")[:60] for name, value in values.items()}
            parts.append(self.t(key, **values))
        if self.error and self.step["line"] == 0:
            parts.append(self.app.texts.explain_error(self.error) or "")
        elif self.step["line"]:
            parts.append(self.t("watch_next", line=self.step["line"]))
        if self.cut and self.number == len(self.steps) - 1:
            parts.append(self.t("watch_cut"))
        return " ".join(filter(None, parts))
