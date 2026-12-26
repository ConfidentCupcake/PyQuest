"""A lesson: short pages with text and examples that you can run. The special pages are in parts.py."""

import tempfile
from pathlib import Path

import pygame

from pyquest import settings
from pyquest.content import Code
from pyquest.runner.process import Process
from pyquest.runner.python import command, find_python
from pyquest.scores import FULL
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.states.glossary import GlossaryState
from pyquest.states.parts import PAGE, parts_of
from pyquest.states.watch import WatchState
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_bar, draw_panel
from pyquest.ui.rich import measure

GAP = 7


class Example:
    """One code block on the page, and what happened when it ran."""

    def __init__(self, code: Code):
        self.code, self.process = code, None
        self.guess, self.output, self.done = None, "", code.mode == "show"

    @property
    def asks(self) -> bool:
        """True while the player still has to predict the output."""
        return self.code.mode == "predict" and self.guess is None

    def start(self, app) -> None:
        folder = Path(tempfile.mkdtemp(prefix="pyquest_"))
        script = folder / "example.py"
        script.write_text(self.code.text, encoding="utf-8")
        text = "".join(f"{line}\n" for line in self.code.inputs)
        python = find_python(app.save.options["python"])
        self.process = Process(command(python, script), folder, 10, text)

    def update(self) -> bool:
        """True in the moment when the program has ended."""
        if not self.process or self.done:
            return False
        ended = not self.process.running
        for kind, text in self.process.poll():
            self.output += text if kind == "out" else self.short_error(text)
        if ended:
            self.done = True
            place = 0
            for echo in self.code.inputs:  # show typed input where a terminal would show it
                printed = self.output.partition("Traceback")[0]
                asked = [at for at in (printed.find("? ", place), printed.find(": ", place)) if at >= 0]
                if asked:
                    place = min(asked) + 2
                    self.output = f"{self.output[:place]}{echo}\n{self.output[place:]}"
        return ended

    @staticmethod
    def short_error(text: str) -> str:
        """Tracebacks name a temporary folder. Show only the file name."""
        lines = []
        for line in text.split("\n"):
            if 'File "' in line:
                start, _, rest = line.partition('File "')
                path, _, end = rest.partition('"')
                line = f'{start}File "{Path(path).name}"{end}'
            lines.append(line)
        return "\n".join(lines)

    @property
    def matched(self) -> bool:
        return self.guess is not None and self.guess.replace("\\n", "\n").split() == self.output.split()


class LessonState(State):
    has_glossary = True
    music = "lesson"

    def __init__(self, app, chapter, lesson):
        super().__init__(app)
        self.chapter, self.lesson = chapter, lesson
        self.names, pages, self.parts = zip(*parts_of(self), strict=True)
        self.pages = [[Example(b) if isinstance(b, Code) else b for b in page] for page in pages]
        self.page, self.scroll, self.target = 0, 0.0, 0.0
        self.entry = Entry(multiline=True)
        self.links = []  # the underlined words, with their places on the screen
        if self.part:
            self.part.open()

    @property
    def part(self):
        """The special page that is open, or None on a page with text and examples."""
        return self.parts[self.page]

    @property
    def size(self) -> float:
        return 8 * self.app.save.options["text_size"] / 100

    @property
    def blocks(self) -> list:
        return self.pages[self.page]

    @property
    def waiting(self) -> Example | None:
        """The next example on this page that has not run yet."""
        return next((b for b in self.blocks if isinstance(b, Example) and not b.done), None)

    def close(self):
        for page in self.pages:
            for block in page:
                if isinstance(block, Example) and block.process:
                    block.process.stop()
        for part in filter(None, self.parts):
            part.close()

    @property
    def watchable(self) -> Example | None:
        """The example that F9 plays line by line: the last one that ran. Nobody can cheat this way."""
        ran = [b for b in self.blocks if isinstance(b, Example) and b.done and b.process]
        return ran[-1] if ran else None

    def glossary_words(self):
        """What this lesson teaches, then everything else that appears on the page."""
        glossary, place = self.app.glossary, f"{self.chapter.id}/{self.lesson.id}"
        code = [b.code.text for b in self.blocks if isinstance(b, Example)]
        texts = [self.pick(b) for b in self.blocks if not isinstance(b, Example)]
        own = [word for word in glossary.words if word["lesson"] == place]
        return own + [w for w in glossary.words_in(texts, code) if w["lesson"] != place]

    def click(self, event) -> None:
        """A click on an underlined word opens the glossary there."""
        for box, word in self.links:
            if box.collidepoint(event.pos):
                words = self.glossary_words()
                if not any(word is other for other in words):
                    words.append(word)
                self.sound("open")
                self.app.push(GlossaryState(self.app, words, word))
                return

    # --- input --------------------------------------------------------------
    def handle(self, event):
        example = self.waiting
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.part and self.part.handle(event):
            pass
        elif self.pressed(event, pygame.K_F9) and self.watchable:
            code = self.watchable.code
            self.sound("open")
            self.app.push(WatchState(self.app, code.text, code.inputs))
        elif self.pressed(event, pygame.K_PAGEDOWN, pygame.K_PAGEUP):
            self.target += 80 if event.key == pygame.K_PAGEDOWN else -80
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event)
        elif event.type == pygame.MOUSEWHEEL:
            self.target -= event.y * 24
        elif example and example.asks and not example.process and self.entry.handle(event):
            pass
        elif self.is_enter(event):
            self.go_on(example)
        elif example and example.asks:
            pass  # the other keys belong to the guess, even at the start of an empty line
        elif self.pressed(event, pygame.K_LEFT, pygame.K_BACKSPACE) and self.page:
            self.turn(-1)
        elif self.pressed(event, pygame.K_RIGHT) and not example:
            self.go_on(None)

    def go_on(self, example) -> None:
        if example is None:
            if self.page + 1 < len(self.pages):
                self.turn(1)
            else:
                self.finish()
        elif example.process is None:
            if example.asks:
                example.guess = self.entry.clear()
            self.sound("ok")
            example.start(self.app)

    def turn(self, step: int) -> None:
        self.sound("move")
        self.page += step
        self.scroll = self.target = 0
        self.entry.clear()
        if self.part:
            self.part.open()

    def finish(self) -> None:
        asked = [
            b for page in self.pages for b in page if isinstance(b, Example) and b.code.mode == "predict"
        ]
        if asked:  # points for every right guess; the lesson can be read again to get more
            right = sum(example.matched for example in asked)
            board = f"{self.chapter.id}/lesson/{self.lesson.id}"
            self.app.save.score(board, round(FULL * right / len(asked)), right=right, all=len(asked))
        self.app.save.finish("lessons", f"{self.chapter.id}/{self.lesson.id}", 20)
        self.sound("win")
        self.app.pop()

    def update(self, dt):
        if self.part:
            self.part.update()
            return
        for block in self.blocks:
            if isinstance(block, Example) and block.update():
                if block.guess is not None:
                    self.sound("right" if block.matched else "wrong")
        items, height = self.layout()
        limit = max(0, height - PAGE.h + 16)
        example = self.waiting
        if example and items:  # keep the example that is next in view
            place = next(i for i in items if i[0] is example)
            if place[1] + place[2] > PAGE.h - 20 and self.target == self.scroll == 0:
                self.target = min(limit, place[1] + place[2] - PAGE.h + 60) if place[1] > PAGE.h - 60 else 0
            if example.asks and self.entry.text:  # the guess that is being typed must be visible
                self.target = max(self.target, place[1] + place[2] - PAGE.h + 12)
        if not example and any(
            isinstance(b, Example) and b.process and not getattr(b, "seen", False) for b in self.blocks
        ):
            for block in self.blocks:
                if isinstance(block, Example):
                    block.seen = True
            last = next(i for i in reversed(items) if isinstance(i[0], Example))
            self.target = max(0, last[1] + last[2] - PAGE.h + 20)
        self.target = max(0.0, min(limit, self.target))
        self.scroll += (self.target - self.scroll) * min(1, dt * 12)
        if abs(self.target - self.scroll) < 0.5:
            self.scroll = self.target

    # --- layout and drawing ---------------------------------------------------
    def result_height(self, example: Example) -> float:
        step = self.size * 1.35
        if example.code.mode == "show":
            return 0
        if example.asks:
            return step * (1 + self.entry.rows) + 6 if example is self.waiting else 0
        if not example.process:
            return 0
        rows = max(1, len(self.output_lines(example)))
        guess = (example.guess or "").strip().count("\n")
        extra = 2 + guess if example.guess is not None else 1 if example.code.mode == "error" else 0
        return (rows + 1 + extra) * step + 8

    def output_lines(self, example: Example) -> list[str]:
        width = max(10, int((PAGE.w - 36) / self.char_width(self.size)))
        text = example.output.rstrip("\n") or (self.t("no_output") if example.done else self.t("running"))
        return [line[i : i + width] for line in text.split("\n") for i in range(0, max(1, len(line)), width)][
            :40
        ]

    def layout(self) -> tuple[list, float]:
        """Every block with its place: (block, y, height), counted from the top of the page."""
        items, y = [], 8.0
        for block in self.blocks:
            if isinstance(block, Example):
                height = (block.code.text.count("\n") + 1) * self.size * 1.35 + 10 + self.result_height(block)
            else:
                height = measure(self.app, self.pick(block), PAGE.w - 24, self.size)
            items.append((block, y, height))
            y += height + GAP
        return items, y

    def draw_world(self, world):
        world.blit(self.app.art.backdrop(self.chapter.backdrop), (0, 0))
        self.banner(world)
        self.heading(self.pick(self.lesson.title), 12, midleft=(22, 11))
        draw_panel(world, PAGE)
        draw_bar(world, (380, 14, 80, 5), (self.page + 1) / len(self.pages))
        if self.part:
            self.part.draw_world(world)
            return
        world.set_clip(PAGE.inflate(-2, -4))
        items, _ = self.layout()
        for block, y, height in items:
            if isinstance(block, Example):
                y += PAGE.y - self.scroll
                code_height = height - self.result_height(block)
                pygame.draw.rect(
                    world, settings.PANEL_DARK, (PAGE.x + 10, y, PAGE.w - 20, code_height), border_radius=2
                )
                pygame.draw.rect(
                    world,
                    settings.ACCENT if block is self.waiting else settings.PANEL_EDGE,
                    (PAGE.x + 10, y, 2, code_height),
                )
                if height > code_height:
                    pygame.draw.rect(
                        world,
                        (20, 18, 32),
                        (PAGE.x + 16, y + code_height + 1, PAGE.w - 32, height - code_height - 2),
                        border_radius=2,
                    )
        world.set_clip(None)

    def draw_screen(self, screen):
        if self.names[0] != "how":
            self.text(screen, self.t(f"part_{self.names[self.page]}"), 7, settings.INFO, midright=(460, 8))
        if self.part:
            self.part.draw_screen(screen)
            self.footer(screen, "    ".join(self.part.keys()))
            return
        size, step = self.size, self.size * 1.35
        old = screen.get_clip()
        screen.set_clip(self.app.view.rect_to_screen(PAGE.inflate(-2, -4)))
        self.links.clear()
        for block, y, height in self.layout()[0]:
            y += PAGE.y - self.scroll
            if not isinstance(block, Example):
                self.rich(
                    screen,
                    self.pick(block),
                    (PAGE.x + 12, y, PAGE.w - 24, height + 4),
                    size,
                    links=self.links,
                )
                continue
            fits = self.code_size(block.code.text, PAGE.w - 34, 10**6, size)
            self.code(screen, block.code.text, (PAGE.x + 18, y + 5), fits, step=1.35 * size / fits)
            self.draw_result(screen, block, y + height - self.result_height(block) + 4, step)
        screen.set_clip(old)
        asks = self.waiting is not None and self.waiting.asks
        keys = [self.t("run_it" if self.waiting else "next" if self.page + 1 < len(self.pages) else "finish")]
        if asks:
            keys.append(self.t("new_line"))
        if self.page and not asks:
            keys.append(self.t("prev"))
        if self.watchable:
            keys.append(self.t("watch_key"))
        if not asks:
            keys.append(self.t("glossary_key"))
        if self.layout()[1] > PAGE.h:
            keys.append(self.t("scroll"))
        self.footer(screen, "    ".join(keys))

    def draw_result(self, screen, example, y: float, step: float) -> None:
        x, size = PAGE.x + 22, self.size
        if example.asks:
            if example is self.waiting:
                self.text(screen, self.t("predict"), size * 0.9, settings.INFO, topleft=(x, y))
                self.entry.draw(self, screen, (x, y + step, PAGE.w - 50, step * self.entry.rows), size)
            return
        if not example.process:
            return
        if example.guess is not None:
            guess = example.guess.strip() or "-"
            label = f"{self.t('your_guess')}: "
            for number, line in enumerate(guess.split("\n")):
                shown = (label if number == 0 else " " * len(label)) + line
                self.text(screen, shown, size, settings.DIM, topleft=(x, y))
                y += step
            if example.done:
                key, color = (
                    ("guess_right", settings.GOOD) if example.matched else ("guess_close", settings.ACCENT)
                )
                self.text(screen, self.t(key), size, color, topleft=(x, y))
            y += step
        elif example.code.mode == "error":
            self.text(screen, self.t("error_expected"), size, settings.INFO, topleft=(x, y))
            y += step
        self.text(screen, self.t("output"), size * 0.85, settings.DIM, topleft=(x, y))
        for number, line in enumerate(self.output_lines(example), 1):
            self.text(screen, line, size, settings.TEXT, topleft=(x, y + number * step))

    def __repr__(self):
        return f"LessonState({self.chapter.id}/{self.lesson.id}, {WIDTH}x{HEIGHT})"
