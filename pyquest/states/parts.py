"""The special pages of a lesson: what it is for, line by line, your turn, and the end."""

import json
import tempfile

import pygame

from pyquest import settings
from pyquest.games.golf import same
from pyquest.games.story import line_values
from pyquest.runner.checks import Messages
from pyquest.runner.python import HERE, command, find_python
from pyquest.states.play import trouble
from pyquest.states.watch import WatchState
from pyquest.ui.editor import Editor
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel
from pyquest.ui.rich import measure

PAGE = pygame.Rect(20, 28, 440, 224)
TRIES = 2  # so many wrong tries, and the solution can be shown


class Part:
    """One page. lesson is the LessonState it belongs to; it has all the helpers for drawing."""

    def __init__(self, lesson):
        self.lesson, self.app = lesson, lesson.app

    def open(self) -> None:
        """Called when the player comes to this page."""

    def close(self) -> None:
        """Stop programs that still run."""

    def handle(self, event) -> bool:
        """True when the event was used. Enter and the arrows turn the page otherwise."""
        return False

    def update(self) -> None:
        pass

    def draw_world(self, world) -> None:
        pass

    def draw_screen(self, screen) -> None:
        pass

    def keys(self) -> list[str]:
        return [self.lesson.t("next")]

    def run(self, script: str, job: dict) -> Messages:
        python = find_python(self.app.save.options["python"])
        folder = tempfile.mkdtemp(prefix="pyquest_")
        return Messages(command(python, HERE / script), folder, 8, json.dumps(job))


class WhyPart(Part):
    """The person of this building tells what the lesson is good for."""

    BUBBLE = pygame.Rect(146, 0, 296, 0)

    def __init__(self, lesson, text: dict):
        super().__init__(lesson)
        self.words = text

    def bubble(self) -> pygame.Rect:
        size = 9 * self.lesson.size / 8
        height = measure(self.app, self.lesson.pick(self.words), self.BUBBLE.w - 28, size) + 26
        return pygame.Rect(self.BUBBLE.x, max(34, 128 - height / 2), self.BUBBLE.w, height)

    def draw_world(self, world):
        person = self.app.art.character(self.lesson.chapter.npc, "down", self.app.time * 2 % 2)
        person = pygame.transform.scale_by(person, 4)
        world.blit(person, person.get_rect(midbottom=(84, 176)))
        box = self.bubble()
        draw_panel(world, box, settings.PANEL_DARK)
        points = [(box.x + 1, 122), (box.x - 9, 128), (box.x + 1, 134)]
        pygame.draw.polygon(world, settings.PANEL_DARK, points)
        pygame.draw.lines(world, settings.PANEL_EDGE, False, points)

    def draw_screen(self, screen):
        lesson, box = self.lesson, self.bubble()
        lesson.rich(screen, lesson.pick(self.words), box.inflate(-28, -22), 9 * lesson.size / 8)


class LinesPart(Part):
    """A short program, explained one line after the other, with the values that Python really had."""

    TOP = 40

    def __init__(self, lesson, code, notes: dict):
        super().__init__(lesson)
        self.code, self.notes, self.at = code, notes, 0
        self.lines = code.text.split("\n")
        self.rows = [n for n, line in enumerate(self.lines) if line.strip()]
        self.values, self.messages = {}, None

    def open(self):
        if self.code.mode != "show" and not self.values and not self.messages:
            job = {"code": self.code.text, "inputs": self.code.inputs, "name": "main.py"}
            self.messages = self.run("steps.py", job)

    def close(self):
        if self.messages:
            self.messages.process.stop()

    def update(self):
        if self.messages:
            ended = not self.messages.running
            for answer in self.messages.poll():
                self.values = line_values(answer["steps"], answer["out"], self.code.text)
            if self.values or ended:
                self.messages.process.stop()
                self.messages = None

    def handle(self, event):
        lesson = self.lesson
        forward = lesson.is_enter(event) or lesson.pressed(event, pygame.K_RIGHT, pygame.K_DOWN)
        if forward and self.at < len(self.rows) - 1:
            self.at += 1
        elif lesson.pressed(event, pygame.K_LEFT, pygame.K_UP, pygame.K_BACKSPACE) and self.at:
            self.at -= 1
        elif lesson.pressed(event, pygame.K_F9) and self.code.mode != "show":
            lesson.sound("open")
            self.app.push(WatchState(self.app, self.code.text, self.code.inputs))
            return True
        else:
            return lesson.pressed(event, pygame.K_UP, pygame.K_DOWN)
        lesson.sound("move")
        return True

    @property
    def size(self) -> float:
        """Text size: the program and its longest note have to fit on the page."""
        return min(self.lesson.size * 1.1, 168 / len(self.lines) / 1.45, 10)

    @property
    def note_size(self) -> float:
        return min(self.lesson.size * 1.1, self.size * 1.25)

    @property
    def step(self) -> float:
        return self.size * 1.45

    def note_box(self) -> pygame.Rect:
        top = self.TOP + len(self.lines) * self.step + 12
        return pygame.Rect(PAGE.x + 10, top, PAGE.w - 20, PAGE.bottom - top - 8)

    def draw_world(self, world):
        height = len(self.lines) * self.step + 8
        pygame.draw.rect(
            world, settings.PANEL_DARK, (PAGE.x + 10, self.TOP - 4, PAGE.w - 20, height), border_radius=2
        )
        y = self.TOP + self.rows[self.at] * self.step
        pygame.draw.rect(world, (92, 78, 60), (PAGE.x + 12, y - 0.5, PAGE.w - 24, self.step), border_radius=1)

    def value(self, row: int) -> str:
        return self.values.get(row + 1, "")

    def draw_screen(self, screen):
        lesson, size = self.lesson, self.size
        lesson.code(screen, self.code.text, (PAGE.x + 30, self.TOP), size, step=self.step / size)
        char = lesson.char_width(size)
        for index, row in enumerate(self.rows):
            y = self.TOP + row * self.step
            color = settings.ACCENT if index == self.at else settings.DIM
            lesson.text(screen, str(row + 1), size * 0.85, color, topright=(PAGE.x + 25, y + 0.5))
            if index <= self.at and self.value(row):
                x = PAGE.x + 30 + (max(26, len(self.lines[row])) + 2) * char
                room, text = int((PAGE.right - 14 - x) / char), self.value(row)
                if room > 3:
                    text = text if len(text) <= room else text[: room - 1] + "…"
                    lesson.text(screen, text, size, settings.GOOD, topleft=(x, y))
        note = lesson.pick(self.notes)[self.at]
        lesson.rich(screen, note, self.note_box().inflate(-8, 0), self.note_size)

    def keys(self):
        lesson = self.lesson
        first = "next_line" if self.at < len(self.rows) - 1 else "next"
        return [lesson.t(first), lesson.t("prev")] + (
            [lesson.t("watch_key")] if self.code.mode != "show" else []
        )


class TurnPart(Part):
    """A small exercise with an editor. What the program prints is compared with the solution."""

    CODE = pygame.Rect(26, 0, 252, 0)

    def __init__(self, lesson, turn):
        super().__init__(lesson)
        self.turn, self.editor = turn, Editor(turn.starter)
        self.editor.row = next((n for n, line in enumerate(self.editor.lines) if not line.strip()), 0)
        self.editor.column = len(self.editor.lines[self.editor.row])
        self.wanted, self.asking = [], None  # what the solution prints
        self.messages, self.events = None, []
        self.note, self.tries, self.solved, self.solution = "", 0, False, False

    @property
    def inputs(self) -> list[str]:
        return ["".join(f"{line}\n" for line in lines) for lines in self.turn.inputs or [[]]]

    def open(self):
        if not self.wanted and not self.asking:
            self.asking = self.run("golf.py", {"code": self.turn.solution, "inputs": self.inputs})

    def close(self):
        for messages in (self.asking, self.messages):
            if messages:
                messages.process.stop()

    def handle(self, event):
        lesson = self.lesson
        if self.solved and lesson.is_enter(event):
            return False
        if lesson.pressed(event, pygame.K_PAGEDOWN, pygame.K_PAGEUP):
            lesson.turn(1 if event.key == pygame.K_PAGEDOWN else -1)
        elif lesson.pressed(event, pygame.K_F5):
            if not self.messages and self.wanted:
                lesson.sound("ok")
                self.events, self.note, self.solved = [], "", False
                self.messages = self.run("golf.py", {"code": self.editor.text, "inputs": self.inputs})
        elif lesson.pressed(event, pygame.K_F1) and self.tries >= TRIES:
            lesson.sound("switch")
            self.solution = not self.solution
        elif lesson.pressed(event, pygame.K_F9):
            lesson.sound("open")
            inputs = (self.turn.inputs or [[]])[0]
            self.app.push(WatchState(self.app, self.editor.text, inputs))
        elif not self.messages:
            before = self.editor.version
            self.editor.handle(event)
            if self.editor.version != before:
                self.solved = False
        return True

    def update(self):
        if self.asking:
            ended = not self.asking.running
            self.wanted += [event["output"].rstrip() for event in self.asking.poll()]
            if ended or len(self.wanted) == len(self.inputs):
                self.asking.process.stop()
                self.asking = None
        if self.messages:
            ended = not self.messages.running
            self.events += self.messages.poll()
            if ended:
                self.judge()

    def judge(self) -> None:
        """Compare every run with the solution and say what is different."""
        lesson, problem = self.lesson, trouble(self.app, self.messages)
        self.messages.process.stop()
        self.messages = None
        missing = [word for word in self.turn.needs if word not in self.editor.text]
        for number, wanted in enumerate(self.wanted):
            if number >= len(self.events):
                self.note = problem
                break
            printed = self.events[number]["output"]
            if not same(printed, wanted):
                given = ", ".join((self.turn.inputs or [[]])[number])
                start = lesson.t("turn_with", given=f"`{given}`") + "\n" if given else ""
                self.note = start + lesson.t("turn_wrong")
                break
        else:
            if missing:
                self.note = lesson.t("turn_needs", word=f"`{missing[0]}`")
            else:
                self.solved = True
                self.app.save.finish("practice", f"turn/{lesson.chapter.id}/{lesson.lesson.id}", 5)
        self.tries += not self.solved
        lesson.sound("right" if self.solved else "wrong")

    # --- drawing ------------------------------------------------------------
    def places(self) -> tuple[pygame.Rect, pygame.Rect]:
        """The editor, and the box beside it."""
        task = measure(self.app, self.lesson.pick(self.turn.task), PAGE.w - 24, 8)
        top = PAGE.y + 12 + task
        middle = 200 if self.solution else 284  # a solution needs more room than the output
        return (
            pygame.Rect(26, top, middle - 30, PAGE.bottom - top - 6),
            pygame.Rect(middle, top, 454 - middle, PAGE.bottom - top - 6),
        )

    def editor_size(self, width: float) -> float:
        """Long lines get smaller letters. Below 6.25 the editor scrolls to the side instead."""
        code = f"{self.turn.starter}\n{self.turn.solution}"
        longest = max(map(len, code.split("\n"))) + 6  # with the line numbers and the cursor
        return max(6.25, self.lesson.code_size("x" * longest, width, 10**6, 8))

    def draw_world(self, world):
        for box in self.places():
            draw_panel(world, box, settings.PANEL_DARK)

    def draw_screen(self, screen):
        lesson = self.lesson
        lesson.rich(screen, lesson.pick(self.turn.task), (PAGE.x + 12, PAGE.y + 7, PAGE.w - 24, 60), 8)
        code, box = self.places()
        room = code.inflate(-8, -12)
        self.editor.draw(lesson, screen, room, self.editor_size(room.w), active=not self.messages)
        x, y, width = box.x + 7, box.y + 6, box.w - 14
        room = int(width / lesson.char_width(7.5))

        def lines(title: str, text: str, color, most: int):
            nonlocal y
            lesson.text(screen, title, 7.5, settings.ACCENT, topleft=(x, y))
            y += 11
            shown = [part[: room - 1] + "…" if len(part) > room else part for part in text.split("\n")]
            if len(shown) > most:
                shown = [*shown[: most - 1], "…"]
            for part in shown:
                lesson.text(screen, part or " ", 7.5, color, topleft=(x, y))
                y += 10
            y += 4

        if self.solution:
            lesson.text(screen, lesson.t("turn_solution"), 7.5, settings.ACCENT, topleft=(x, y))
            size = lesson.code_size(self.turn.solution, width, box.h - 26, 7.5)
            lesson.code(screen, self.turn.solution, (x, y + 11), size)
            return
        bad = next(
            (
                n
                for n, e in enumerate(self.events)
                if n < len(self.wanted) and not same(e["output"], self.wanted[n])
            ),
            0,
        )
        if self.wanted:
            given = ", ".join((self.turn.inputs or [[]])[bad])
            title = lesson.t("turn_wanted") + (f" ({given})" if given else "")
            lines(title, self.wanted[bad], settings.TEXT, 6)
        if self.messages or self.asking:
            lesson.text(screen, lesson.t("running"), 7.5, settings.DIM, topleft=(x, y))
        elif self.solved:
            lesson.rich(screen, lesson.t("turn_right"), (x, y, width, 40), 8, settings.GOOD)
        elif self.note:
            if bad < len(self.events):
                printed = self.events[bad]["output"].rstrip() or lesson.t("no_output")
                lines(lesson.t("turn_yours"), printed, settings.BAD, 5)
            lesson.rich(screen, self.note, (x, y, width, box.bottom - y - 4), 7)

    def keys(self):
        lesson = self.lesson
        if self.solved:
            return [lesson.t("next"), lesson.t("turn_back")]
        found = [lesson.t("turn_check"), lesson.t("turn_skip"), lesson.t("turn_back")]
        return found + ([lesson.t("turn_show")] if self.tries >= TRIES else [])


class EndPart(Part):
    """Finish the lesson, or read on."""

    def __init__(self, lesson, title: dict):
        super().__init__(lesson)
        self.title, self.menu = title, Menu(2)

    def handle(self, event):
        lesson = self.lesson
        if self.menu.handle(lesson, event):
            if self.menu.selected == 0:
                lesson.finish()
            else:
                lesson.turn(1)
            return True
        return lesson.pressed(event, pygame.K_RIGHT)

    def draw_world(self, world):
        lesson = self.lesson
        lesson.heading(lesson.t("lesson_end"), 16, center=(240, 84))
        for row in range(2):
            rect = self.menu.rects[row] = pygame.Rect(70, 118 + row * 34, 340, 26)
            chosen = row == self.menu.selected
            draw_panel(world, rect, settings.PANEL_EDGE if chosen else settings.PANEL_DARK)

    def draw_screen(self, screen):
        lesson = self.lesson
        words = lesson.t("lesson_finish"), f"{lesson.t('part_extra')}: {lesson.pick(self.title)}"
        for row, text in enumerate(words):
            color = settings.ACCENT if row == self.menu.selected else settings.TEXT
            lesson.text(screen, text, 9, color, center=self.menu.rects[row].center)
        lesson.text(screen, lesson.t("lesson_extra"), 7.5, settings.DIM, center=(240, 200))

    def keys(self):
        return [self.lesson.t("lesson_choose"), self.lesson.t("prev")]


def parts_of(lesson) -> list[tuple[str, list, Part | None]]:
    """All pages of a lesson in order: (name of the part, blocks, special page or None)."""
    more, pages = lesson.lesson.deeper, [("how", page, None) for page in lesson.lesson.pages]
    if not more:
        return pages
    return [
        ("why", [], WhyPart(lesson, more.why)),
        *pages,
        ("lines", [], LinesPart(lesson, more.lines, more.notes)),
        *(("mistakes", page, None) for page in more.mistakes),
        ("turn", [], TurnPart(lesson, more.turn)),
        ("end", [], EndPart(lesson, more.title)),
        *(("extra", page, None) for page in more.extra),
    ]
