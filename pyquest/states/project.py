"""The project screen: your editor, a console for running, and the checks."""

import os
import re
import subprocess
import sys

import pygame

from pyquest import settings
from pyquest.content import Project
from pyquest.runner.checks import Check, Folder, Messages
from pyquest.runner.process import Process
from pyquest.runner.python import HERE, command, find_python, has_package, hides_module
from pyquest.states.base import WIDTH, State
from pyquest.states.coach import Coach
from pyquest.states.watch import WatchState
from pyquest.ui.editor import Editor
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_panel
from pyquest.ui.rich import measure

EDITOR = pygame.Rect(6, 27, 296, 227)
SIDE = pygame.Rect(306, 27, 168, 227)
TEXT_SIZE = 7.2


class Painter:
    """The player's own highlighter from chapter 15. It runs in its own process and may be slow or fail."""

    def __init__(self, app):
        folder = app.project_dir / "lighthouse" / "highlighter"
        python = find_python(app.save.options["python"])
        self.messages = Messages(command(python, HERE / "painter.py", folder), folder, limit=None)
        self.asked, self.lines = None, None

    def colours(self, code: str):
        for message in self.messages.poll():
            if message["id"] == self.count and message["spans"] is not None:
                self.lines = self.cut(self.asked, message["spans"])
        if code != self.asked:
            self.asked, self.lines, self.count = code, None, getattr(self, "count", 0) + 1
            import json

            self.messages.process.send(json.dumps({"id": self.count, "code": code}) + "\n")
        return self.lines

    @staticmethod
    def cut(code: str, spans: list) -> list:
        """Turn (row, start, end, kind) spans into the pieces that the editor draws."""
        lines = []
        for number, line in enumerate(code.split("\n"), 1):
            pieces, column = [], 0
            for _, start, end, kind in sorted(s for s in spans if s[0] == number):
                if start >= column and end <= len(line):
                    pieces += [(line[column:start], "plain"), (line[start:end], kind)]
                    column = end
            pieces.append((line[column:], "plain"))
            lines.append([piece for piece in pieces if piece[0]])
        return lines

    def stop(self):
        self.messages.process.stop()


class ProjectState(State):
    has_glossary = True
    music = "project"
    key_repeat = True

    def __init__(self, app, project: Project, chapter=None):
        super().__init__(app)
        self.project, self.chapter = project, chapter
        self.python = find_python(app.save.options["python"])
        self.folder = Folder(project, app.project_dir)
        self.names, self.file = self.folder.names(), 0
        self.editors, self.stamps, self.saved = {}, {}, {}
        self.mode, self.hint, self.scroll = "task", 0, 0.0
        self.process, self.check, self.console = None, None, []
        self.entry, self.note, self.note_time, self.error_line = Entry(), "", 0.0, (None, 0)
        self.missing = [n for n in project.needs if not has_package(self.python, n)]
        self.painter = Painter(app) if app.save.options["own_highlighter"] else None
        self.open_file(self.names.index(project.main))
        first = project.kind != "plot" and "project" not in app.save["tutorials"]
        self.coach = Coach(self, "project") if first else None

    # --- files ----------------------------------------------------------------
    @property
    def name(self) -> str:
        return self.names[self.file]

    @property
    def editor(self) -> Editor:
        return self.editors[self.name]

    def open_file(self, number: int) -> None:
        self.file = number % len(self.names)
        if self.name not in self.editors:
            self.editors[self.name] = Editor(self.folder.read(self.name))
            self.editors[self.name].painter = self.painter
            self.stamps[self.name] = self.folder.stamp(self.name)
            self.saved[self.name] = self.editor.version

    def changed(self, name: str) -> bool:
        return self.editors[name].version != self.saved[name]

    def save_files(self) -> None:
        for name, editor in self.editors.items():
            if self.changed(name):
                self.folder.write(name, editor.text)
                self.stamps[name], self.saved[name] = self.folder.stamp(name), editor.version

    def look_outside(self) -> None:
        """Another editor saved a file: load it, unless there are changes here that would be lost."""
        for name, editor in self.editors.items():
            stamp = self.folder.stamp(name)
            if stamp and stamp != self.stamps[name] and not self.changed(name):
                self.stamps[name] = stamp
                text = self.folder.read(name)
                if text != editor.text:
                    row = editor.row
                    editor.remember("outside")
                    editor.set_text(text)
                    editor.row = min(row, len(editor.lines) - 1)
                    self.saved[name] = editor.version
                    self.say(self.t("changed_outside"))

    def say(self, text: str) -> None:
        self.note, self.note_time = text, 4.0

    def enter(self):
        if self.name in self.editors:
            self.look_outside()

    def close(self):
        self.save_files()
        for running in (self.process, self.painter):
            if running:
                running.stop()
        if self.check and not self.check.done:
            self.check.finish()

    # --- input ------------------------------------------------------------------
    def handle(self, event):
        shift = event.type == pygame.KEYDOWN and getattr(event, "mod", 0) & pygame.KMOD_SHIFT
        if self.coach:
            if self.pressed(event, pygame.K_ESCAPE):
                self.end_tutorial()
            elif not self.coach.handle(event):
                self.use(event)
            self.follow_coach()
        elif shift and event.key == pygame.K_F1 and not self.process and self.project.kind != "plot":
            self.mode, self.coach = "task", Coach(self, "project")
        else:
            self.use(event)

    def follow_coach(self) -> None:
        if self.coach:
            self.coach.check()
            if self.coach.over:
                self.end_tutorial()

    def end_tutorial(self) -> None:
        self.coach = None
        if "project" not in self.app.save["tutorials"]:
            self.app.save["tutorials"].append("project")
            self.app.save.write()

    def use(self, event) -> None:
        ctrl = event.type == pygame.KEYDOWN and getattr(event, "mod", 0) & pygame.KMOD_CTRL
        if self.process:
            if self.pressed(event, pygame.K_F5, pygame.K_ESCAPE) or ctrl and event.key == pygame.K_c:
                self.stop_program()
            elif self.is_enter(event):
                line = self.entry.clear()
                self.print_line("in", line + "\n")
                self.process.send(line + "\n")
            else:
                self.entry.handle(event)
            return
        if event.type == pygame.MOUSEWHEEL:
            self.scroll -= event.y * 20
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = self.app.view.to_world(event.pos)
            if EDITOR.collidepoint(point):
                self.editor.click(self, self.text_rect, point, self.size)
        elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
            point = self.app.view.to_world(event.pos)
            if EDITOR.collidepoint(point):
                self.editor.click(self, self.text_rect, point, self.size, select=True)
        elif self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_F5):
            self.run_program()
        elif self.pressed(event, pygame.K_F6) and self.project.tests:
            self.run_checks()
        elif self.pressed(event, pygame.K_F1):
            self.next_hint()
        elif self.pressed(event, pygame.K_F2):
            self.open_file(self.file + (-1 if event.mod & pygame.KMOD_SHIFT else 1))
            self.sound("switch")
        elif self.pressed(event, pygame.K_F9):
            self.watch()
        elif self.pressed(event, pygame.K_F3):
            self.show_folder()
        elif self.pressed(event, pygame.K_F4) and self.is_done:
            self.app.push(SolutionState(self.app, self.project))
        elif self.pressed(event, pygame.K_F7) and self.project.show and self.is_done:
            from pyquest.states.show import SHOWS

            self.save_files()
            self.app.push(SHOWS[self.project.show](self.app, self.project, self.folder, self.python))
        elif ctrl and event.key in (pygame.K_UP, pygame.K_DOWN):
            self.scroll += 20 if event.key == pygame.K_DOWN else -20
        elif ctrl and event.key == pygame.K_s:
            self.save_files()
            self.say(self.t("saved"))
        else:
            self.editor.handle(event)

    def watch(self) -> None:
        """Play the file line by line, with the answers that were typed in the last run."""
        self.save_files()
        typed = [line for kind, text in self.console if kind == "in" for line in text.splitlines()]
        if "input(" in self.editor.text and not typed:
            self.mode, self.console, self.scroll = "console", [], 0
            self.print_line("help", self.t("watch_input"))
            return
        self.sound("open")
        self.app.push(WatchState(self.app, self.editor.text, typed, self.folder.path, self.name))

    @property
    def is_done(self) -> bool:
        save = self.app.save
        return any(self.project.id in save[kind] for kind in ("projects", "practice", "quests"))

    def next_hint(self) -> None:
        if self.mode != "task":
            self.mode = "task"
        elif self.project.hints:
            self.hint = (self.hint + 1) % (len(self.project.hints) + 1)
        self.scroll = 0

    def show_folder(self) -> None:
        """Open the project folder, so that you can use MyCodeEditor or any other editor."""
        self.save_files()
        path = str(self.folder.path)
        if os.name == "nt":
            os.startfile(path)
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])

    # --- running ------------------------------------------------------------------
    def print_line(self, kind: str, text: str) -> None:
        if self.console and self.console[-1][0] == kind:
            self.console[-1][1] += text
        else:
            self.console.append([kind, text])

    def run_program(self) -> None:
        self.save_files()
        self.mode, self.console, self.scroll, self.error_line = "console", [], 0, (None, 0)
        hidden = hides_module(self.names)
        if hidden:
            self.print_line("info", self.t("hides_module", name=hidden) + "\n")
        name = (
            self.name if self.project.kind == "plot" or len(self.project.starter) == 1 else self.project.main
        )
        self.sound("ok")
        self.process = Process(command(self.python, self.folder.path / name), self.folder.path)
        self.entry.clear()

    def stop_program(self) -> None:
        self.process.stop()
        self.process = None
        self.print_line("info", "\n" + self.t("program_stopped"))

    def run_checks(self) -> None:
        self.save_files()
        self.mode, self.scroll = "checks", 0
        if self.check and not self.check.done:
            self.check.finish()
        if self.missing:
            self.missing = [n for n in self.project.needs if not has_package(self.python, n)]
        if self.missing:
            self.check = None
            return
        self.sound("ok")
        self.check = Check(self.project, self.folder.path, self.python)

    def update(self, dt):
        self.note_time = max(0.0, self.note_time - dt)
        if self.coach:
            self.coach.update(dt)
            self.follow_coach()
        self.look_clock = getattr(self, "look_clock", 0.0) + dt
        if self.look_clock > 0.7:
            self.look_clock = 0.0
            self.look_outside()
        if self.process:
            ended = not self.process.running
            for kind, text in self.process.poll():
                self.print_line(kind, text)
            if ended:
                self.program_ended()
        if self.check and not self.check.done:
            self.check.update()
            if self.check.done:
                self.checks_ended()

    def program_ended(self) -> None:
        process, self.process = self.process, None
        process.close_input()
        errors = "".join(text for kind, text in self.console if kind == "err")
        if process.flooded:
            self.print_line("info", "\n" + self.t("program_flood"))
        elif process.code:
            self.print_line("info", "\n" + self.t("program_code", code=process.code))
            explained = self.app.texts.explain_error(errors)
            if explained:
                self.print_line("help", "\n" + explained)
            self.error_line = self.find_line(errors)
        else:
            self.print_line("info", "\n" + self.t("program_ended"))

    def find_line(self, errors: str) -> tuple[str | None, int]:
        """The file and line that the traceback names last, if it is one of yours."""
        for path, line in reversed(re.findall(r'File "([^"]+)", line (\d+)', errors)):
            name = os.path.basename(path)
            if name in self.names:
                self.open_file(self.names.index(name))
                self.editor.row = min(int(line), len(self.editor.lines)) - 1
                self.editor.column, self.editor.anchor = 0, None
                return name, int(line)
        return None, 0

    def checks_ended(self) -> None:
        save, project = self.app.save, self.project
        if not self.check.passed:
            self.sound("wrong")
            return
        before = save.level
        kind, xp = {"bug": ("practice", 30), "quest": ("quests", 60)}.get(project.kind, ("projects", 100))
        gained = save.finish(kind, project.id, xp)
        if self.check.stretch:
            gained += save.finish("stretch", project.id, 40)
        text = self.t("all_passed") + (f"  {self.t('xp_gain', xp=gained)}" if gained else "")
        if save.level > before:
            text += "  " + self.t("level_up", level=save.level)
        self.say(text)
        self.sound("level" if save.level > before else "win")

    # --- drawing ---------------------------------------------------------------------
    @property
    def size(self) -> float:
        return 7.6 * self.app.save.options["text_size"] / 100

    @property
    def text_rect(self) -> pygame.Rect:
        return EDITOR.inflate(-8, -10).move(0, 1)

    def draw_world(self, world):
        world.blit(self.app.art.backdrop(self.chapter.backdrop if self.chapter else "town"), (0, 0))
        self.banner(world)
        self.heading(self.pick(self.project.title), 12, midleft=(8, 11))
        draw_panel(world, EDITOR, settings.PANEL_DARK)
        draw_panel(world, SIDE)
        if self.mode == "console" and self.process:
            draw_panel(
                world, (SIDE.x + 4, SIDE.bottom - 20, SIDE.w - 8, 16), settings.PANEL_DARK, settings.ACCENT
            )
        if self.coach:
            self.coach.draw_world(world)

    def draw_screen(self, screen):
        wrong = self.error_line[1] if self.error_line[0] == self.name else 0
        self.editor.draw(self, screen, self.text_rect, self.size, active=not self.process, error_line=wrong)
        label = self.name + (" *" if self.changed(self.name) else "")
        if len(self.names) > 1:
            label += f"   {self.t('file_of', number=self.file + 1, all=len(self.names))}"
        self.text(screen, label, 7.5, settings.TEXT, midright=(EDITOR.right - 4, 12))
        title = {"task": "task", "console": "console", "checks": "checks"}[self.mode]
        self.text(screen, self.t(title), 8, settings.ACCENT, topleft=(SIDE.x + 7, SIDE.y + 5))
        room = pygame.Rect(SIDE.x + 7, SIDE.y + 18, SIDE.w - 14, SIDE.h - (42 if self.process else 24))
        text, color = self.side_text()
        height = measure(self.app, text, room.w, TEXT_SIZE)
        most = max(0, height - room.h)
        if self.mode == "console":
            most = self.draw_console(screen, room)
        else:
            self.scroll = max(0, min(self.scroll, most))
            self.rich(screen, text, room, TEXT_SIZE, color, self.scroll)
        if most and not self.process:
            self.text(
                screen, self.t("scroll_panel"), 6.5, settings.DIM, topright=(SIDE.right - 6, SIDE.y + 6)
            )
        if self.process:
            self.entry.draw(self, screen, (SIDE.x + 8, SIDE.bottom - 20, SIDE.w - 16, 16), TEXT_SIZE, "> ")
        if self.note_time:
            self.text(screen, self.note, 8, settings.GOOD, midright=(WIDTH - 6, 12))
        if self.coach:
            self.footer(screen, self.t("tutorial_help"))
            self.coach.draw_screen(screen)
        else:
            self.footer(screen, self.t("stop_help" if self.process else "project_help"))

    def side_text(self) -> tuple[str, tuple]:
        if self.mode == "console":
            return "".join(text for _, text in self.console), settings.TEXT
        if self.mode == "checks":
            return self.check_text(), settings.TEXT
        hints, text = self.project.hints, self.pick(self.project.task)
        if self.missing:
            text = f"**{self.t('install_first', names=' '.join(self.missing))}**\n\n" + text
        if self.hint:
            text = "\n\n".join(
                f"**{self.t('hints')} {i + 1}:** {self.pick(h)}" for i, h in enumerate(hints[: self.hint])
            )
        if self.hint < len(hints):
            text += f"\n\n{self.t('show_hint', number=self.hint + 1, all=len(hints))}"
        if self.is_done:
            text += "\n\n" + self.done_text()
        return text, settings.TEXT

    def done_text(self) -> str:
        return self.t("f4_solution") + (f"\n{self.t('f7_show')}" if self.project.show else "")

    def check_text(self) -> str:
        if self.missing:
            return self.t("install_first", names=" ".join(self.missing))
        if not self.check:
            return ""
        lines = []
        for result in self.check.results:
            mark = "✓" if result["ok"] else "✗"
            extra = f"{self.t('stretch')}: " if result["stretch"] else ""
            lines.append(f"**{mark}** {extra}{self.pick(result['name'])}")
            if not result["ok"]:
                lines.append(f"- {self.pick(result['message']).replace('`', chr(39)).replace('**', '* *')}")
        if not self.check.done:
            lines.append(self.t("checking"))
        elif self.check.passed:
            lines += ["", f"**{self.t('all_passed')}**", "", self.done_text()]
        else:
            count = sum(not r["ok"] for r in self.check.results if not r["stretch"])
            lines += ["", self.t("some_failed", count=count)]
        return "\n".join(lines)

    def draw_console(self, screen, room: pygame.Rect) -> int:
        """Program output exactly as printed, only cut at the edge. Returns how many rows do not fit.

        The console begins at its end: scroll is 0 there and negative further up.
        """
        colors = {
            "out": settings.TEXT,
            "err": settings.BAD,
            "in": settings.ACCENT,
            "info": settings.DIM,
            "help": settings.INFO,
        }
        width, step = max(8, int(room.w / self.char_width(TEXT_SIZE))), TEXT_SIZE * 1.35
        rows, column = [[]], 0
        for kind, text in self.console:
            text = re.sub(r'File "[^"]*[\\/]([^"\\/]+)"', r'File "\1"', text) if kind == "err" else text
            for word in (
                re.findall(r"\n|[^\n ]* ?", text[-20000:])
                if kind == "help"
                else re.findall(r"\n|[^\n]", text[-20000:])
            ):
                if word == "\n":
                    rows.append([])
                    column = 0
                    continue
                if column + len(word.rstrip()) > width:
                    rows.append([])
                    column = 0
                if rows[-1] and rows[-1][-1][2] == kind:
                    rows[-1][-1][1] += word
                else:
                    rows[-1].append([column, word, kind])
                column += len(word)
        fits = int(room.h / step)
        last = max(0, len(rows) - fits)
        self.scroll = 0 if self.process else max(-last * step, min(0, self.scroll))
        first = last + round(self.scroll / step)
        for number, row in enumerate(rows[first : first + fits]):
            for start, text, kind in row:
                self.text(
                    screen,
                    text,
                    TEXT_SIZE,
                    colors[kind],
                    topleft=(room.x + start * self.char_width(TEXT_SIZE), room.y + number * step),
                )
        return last


class SolutionState(State):
    """One possible solution, to compare with your own. It is only offered after the checks passed."""

    opaque = False
    key_repeat = True

    def __init__(self, app, project):
        super().__init__(app)
        self.project, self.names, self.file = project, list(project.solution), 0
        self.show()

    def show(self):
        self.editor = Editor(self.project.solution[self.names[self.file]])

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.app.pop()
        elif self.pressed(event, pygame.K_F2):
            self.file = (self.file + 1) % len(self.names)
            self.show()
        elif self.pressed(
            event, pygame.K_UP, pygame.K_DOWN, pygame.K_PAGEUP, pygame.K_PAGEDOWN, pygame.K_HOME, pygame.K_END
        ):
            self.editor.move(event.key, False)
        elif event.type == pygame.MOUSEWHEEL:
            for _ in range(3):
                self.editor.move(pygame.K_UP if event.y > 0 else pygame.K_DOWN, False)

    def draw_world(self, world):
        draw_panel(world, (40, 14, 400, 236), settings.PANEL_DARK, settings.ACCENT)

    def draw_screen(self, screen):
        self.text(
            screen, f"{self.t('solution_of')}: {self.names[self.file]}", 8, settings.ACCENT, topleft=(48, 19)
        )
        self.editor.draw(self, screen, (46, 34, 388, 210), 7.6)
        self.footer(screen, self.t("solution_help"))


def plot_state(app) -> ProjectState:
    """The Building plot: five empty files, idea cards, no tests."""
    ideas = app.course.ideas
    task = {
        code: app.texts.tables[code]["plot_task"]
        + "\n\n"
        + "\n".join(f"- **{idea['title'][code]}:** {idea['text'][code]}" for idea in ideas)
        for code in settings.LANGUAGES
    }
    title = {code: app.texts.tables[code]["plot_title"] for code in settings.LANGUAGES}
    files = {f"plot{i}.py": "" for i in range(1, 6)}
    return ProjectState(app, Project("my_programs", "plot", title, task, [], files, {}, kind="plot"))
