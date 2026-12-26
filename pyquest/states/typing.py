"""The typing test: one line of words that moves past the cursor, or a page of Python code."""

import bisect
import math
import random

import pygame

from pyquest.games.typist import RECORD_ACCURACY, Snippets, Typist, Words
from pyquest.states.base import WIDTH
from pyquest.states.typing_base import TypingScreen

SOURCES = ("en", "de", "python")
AMOUNTS = {"time": (15, 30, 60, 120), "words": (10, 25, 50, 100)}
CARET = 178  # the cursor stays here while the words move past it
LINE = 130  # the height of the line of words
CODE_TOP, CODE_HEIGHT, CODE_LEFT = 88, 128, 45


class TypingState(TypingScreen):
    key_repeat = True  # for Backspace
    KEYS = (("f2", "typing_settings"), ("f3", "typing_scores"), ("esc", "typing_leave"))

    def __init__(self, app):
        super().__init__(app)
        if self.options["source"] not in SOURCES:
            self.options["source"] = app.texts.language
        self.focus = None  # the option that the arrow keys have reached
        self.fades = {}
        self.restart()

    def enter(self):
        if not self.typist.started and self.typist.strict != self.options["strict"]:
            self.restart()  # this was changed in the settings

    def close(self):
        self.app.save.write()

    # --- the test ----------------------------------------------------------------
    @property
    def code(self) -> bool:
        return self.options["source"] == "python"

    @property
    def amount(self) -> int:
        return self.options["amounts"][self.options["kind"]]

    @property
    def key(self) -> str:
        """The high score board: there is one for every kind of test."""
        options, extra = self.options, ""
        if not self.code:
            extra = "+punctuation" * options["punctuation"] + "+numbers" * options["numbers"]
        return f"typing/{options['source']}{extra}/{options['kind']}/{self.amount}"

    def restart(self) -> None:
        options, self.ghost = self.options, self.find_ghost()
        self.seed = seed = self.ghost["seed"] if self.ghost else random.randrange(10**9)
        self.keys = []  # every key of this round: [milliseconds, unit, letters of this unit]
        if self.code:
            source = Snippets(seed)
        else:
            source = Words(options["source"], seed, options["punctuation"], options["numbers"])
        self.typist = Typist(
            source,
            strict=options["strict"],
            **{"words" if options["kind"] == "words" else "seconds": self.amount},
        )
        self.shift, self.scroll = 0.0, 0.0
        self.finished, self.record, self.gained = False, False, 0

    # --- the ghost ------------------------------------------------------------------
    def find_ghost(self) -> dict | None:
        """The round to race against: always the same text, so that it is fair."""
        if self.options["ghost"] == "own":
            return self.app.save["ghosts"].get(self.key)
        if self.options["ghost"] == "best":
            found = [
                {**data["ghosts"][self.key], "name": "" if me else name}
                for name, me, data in self.app.everyone()
                if self.key in data["ghosts"]
            ]
            return max(found, key=lambda ghost: ghost["speed"], default=None)
        return None

    def ghost_place(self) -> tuple[int, int]:
        """Where the ghost is now, as (unit, letters)."""
        done = bisect.bisect_right(self.ghost["keys"], round(self.typist.time * 1000), key=lambda k: k[0])
        return tuple(self.ghost["keys"][done - 1][1:]) if done and self.typist.started else (0, 0)

    def lead(self) -> int:
        """How many letters you are ahead of the ghost. Negative: it is ahead of you."""
        unit, letters = self.ghost_place()
        there = sum(len(u.text) + 1 for u in self.typist.units[:unit]) + letters
        here = sum(len(u.text) + 1 for u in self.typist.units[: self.typist.index])
        return here + len(self.typist.typed[-1]) - there

    def finish(self) -> None:
        self.finished, self.focus = True, None
        speed = round(self.typist.wpm, 1)
        if self.typist.accuracy >= RECORD_ACCURACY and speed > 0:
            self.record = self.app.save.score(self.key, speed, accuracy=round(self.typist.accuracy))
            ghosts = self.app.save["ghosts"]
            if speed > ghosts.get(self.key, {"speed": 0})["speed"]:
                ghosts[self.key] = {"seed": self.seed, "speed": speed, "keys": self.keys}
            self.gained = self.app.save.finish("practice", "arcade/typing", 30)
        self.app.save.write()
        self.sound("win" if self.record else "right")

    # --- input ---------------------------------------------------------------------
    def handle(self, event):
        running = self.typist.started and not self.finished
        if self.pressed(event, pygame.K_TAB):
            self.focus = None
            self.restart()
            self.sound("switch")
        elif self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            if running:
                self.restart()
            else:
                self.app.pop()
        elif not running and self.pressed(event, pygame.K_F2):
            self.set("open", "settings")
        elif not running and self.pressed(event, pygame.K_F3):
            self.set("open", "scores")
        elif not running and self.choose(event):
            pass
        elif self.finished:
            if self.is_enter(event):
                self.restart()
        elif event.type == pygame.TEXTINPUT:
            self.focus = None
            for char in event.text:
                if char.isprintable():
                    self.press(char)
        elif self.is_enter(event):
            self.press("\n")
        elif self.pressed(event, pygame.K_BACKSPACE):
            self.typist.backspace(word=bool(getattr(event, "mod", 0) & (pygame.KMOD_CTRL | pygame.KMOD_ALT)))
            self.note_key()

    def press(self, char: str) -> None:
        self.typist.type(char)
        self.note_key()
        if self.options["clicks"]:
            self.sound("type")
        if self.typist.over and not self.finished:
            self.finish()

    def note_key(self) -> None:
        typist = self.typist
        self.keys.append([round(typist.time * 1000), typist.index, len(typist.typed[-1])])

    def choose(self, event) -> bool:
        """The options and buttons: arrow keys and Enter, or the mouse. True if the event was used."""
        items = self.items()
        if self.pressed(event, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
            step = -1 if event.key in (pygame.K_LEFT, pygame.K_UP) else 1
            self.focus = 0 if self.focus is None else (self.focus + step) % len(items)
            self.sound("move")
            return True
        if self.is_enter(event) and self.focus is not None:
            self.set(*items[self.focus][:2])
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = self.app.view.to_world(event.pos)
            for kind, value, _, rect in items:
                if rect.collidepoint(point):
                    self.focus = None
                    self.set(kind, value)
                    return True
        return False

    def set(self, kind: str, value) -> None:
        options = self.options
        if kind == "open":
            from pyquest.states.scores import ScoresState
            from pyquest.states.typing_options import TypingOptions

            self.sound("open")
            self.focus = None
            app = self.app
            app.push(TypingOptions(app) if value == "settings" else ScoresState(app, self.key))
            return
        if kind == "flag":
            options[value] = not options[value]
        elif kind == "amount":
            options["amounts"][options["kind"]] = value
        else:
            options[kind] = value
        place = None if self.focus is None else (kind, value)
        self.sound("switch")
        self.restart()
        if place:  # the row of options may have changed: keep the focus on the same one
            self.focus = next((i for i, item in enumerate(self.items()) if item[:2] == place), 0)

    def chosen(self, kind: str, value) -> bool:
        if kind == "open":
            return False
        if kind == "flag":
            return self.options[value]
        return value == (self.amount if kind == "amount" else self.options[kind])

    def groups(self) -> list[list[tuple]]:
        flags = [("flag", "punctuation", f"@ {self.t('typing_punctuation')}")]
        flags.append(("flag", "numbers", f"# {self.t('typing_numbers')}"))
        found = [
            [("source", name, self.t(f"typing_{name}")) for name in SOURCES],
            [] if self.code else flags,
            [("kind", name, self.t(f"typing_{name}")) for name in AMOUNTS],
            [("amount", n, str(n)) for n in AMOUNTS[self.options["kind"]]],
        ]
        return [group for group in found if group]

    def items(self) -> list[tuple]:
        """Every option as (kind, value, label, rectangle). The last two are the buttons in the head."""
        char, groups = self.char_width(7), [] if self.finished else self.groups()
        widths = [sum(len(i[2]) * char + 9 for i in group) + 5 for group in groups]
        x, found = (WIDTH - sum(widths) - 6 * (len(groups) - 1)) / 2, []
        for group, width in zip(groups, widths, strict=True):
            left = x + 2.5
            for kind, value, label in group:
                size = len(label) * char + 9
                found.append((kind, value, label, pygame.Rect(round(left), 33, round(size), 14)))
                left += size
            x += width + 6
        x = 160
        for value in ("settings", "scores"):
            label = self.t(value).lower()
            size = len(label) * char + 9
            found.append(("open", value, label, pygame.Rect(round(x), 10, round(size), 14)))
            x += size + 6
        return found

    def update(self, dt):
        typist = self.typist
        typist.update(dt)
        if typist.over and not self.finished:
            self.finish()
        ease = min(1, dt * 16) if self.options["smooth"] else 1
        self.shift += (self.column() - self.shift) * ease
        if self.code:
            self.scroll += (max(0, self.layout()[1][0] - 2) - self.scroll) * ease

    # --- where the letters are -------------------------------------------------------
    def width_of(self, number: int) -> int:
        """The letters a unit takes up, with those typed too many."""
        typed = self.typist.typed[number] if number < len(self.typist.typed) else ""
        return max(len(self.typist.units[number].text), len(typed))

    def column(self) -> int:
        """The place of the cursor in the line of words, in letters."""
        typist = self.typist
        return sum(self.width_of(i) + 1 for i in range(typist.index)) + len(typist.typed[-1])

    def layout(self) -> tuple[list, tuple[int, int]]:
        """For code: the (row, column) of every unit, and of the cursor."""
        row = column = 0
        places, cursor = [], (0, 0)
        for number, unit in enumerate(self.typist.units):
            if unit.lead:
                row += unit.lead.count("\n")
                column = len(unit.lead.rpartition("\n")[2])
            places.append((row, column))
            if number == self.typist.index:
                cursor = (row, column + len(self.typist.typed[-1]))
            if number > self.typist.index and row > cursor[0] + CODE_HEIGHT / self.code_step + 1:
                break
            column += self.width_of(number) + 1
            if unit.end == "\n":
                row, column = row + 1, 0
        return places, cursor

    def look(self, number: int) -> list[tuple[str, tuple]]:
        """The letters of a unit with their colours."""
        typist, unit = self.typist, self.typist.units[number]
        typed = typist.typed[number] if number <= typist.index else ""
        left_out = self.theme.wrong if number < typist.index else self.theme.soft
        letters = [
            (
                char,
                (self.theme.bright if typed[i] == char else self.theme.wrong) if i < len(typed) else left_out,
            )
            for i, char in enumerate(unit.text)
        ]
        return letters + [(char, self.theme.extra) for char in typed[len(unit.text) :]]

    # --- drawing ----------------------------------------------------------------------
    def draw_screen(self, screen):
        screen.fill(self.theme.back)
        self.draw_header(screen)
        if self.finished:
            self.draw_buttons(screen)
            self.draw_result(screen)
            return
        if self.typist.started:
            self.draw_progress(screen)
        else:
            self.draw_options(screen)
        if self.code:
            self.draw_code(screen)
        else:
            self.draw_words(screen)
        if self.typist.started:
            self.draw_keys(screen, [("tab", "typing_new"), ("esc", "typing_stop")])
        else:
            self.draw_keys(screen, [("tab", "typing_new"), ("← → enter", "typing_options"), *self.KEYS])

    def draw_buttons(self, screen) -> None:
        """Settings and high scores, in the head next to the name."""
        for number, (kind, _, label, rect) in enumerate(self.items()):
            if kind == "open":
                box = self.app.view.rect_to_screen(rect)
                color = self.theme.focus if number == self.focus else self.theme.pill
                pygame.draw.rect(screen, color, box, border_radius=3 * self.app.view.scale)
                self.text(screen, label, 7, self.theme.soft, center=rect.center)

    def draw_options(self, screen) -> None:
        view, items, start = self.app.view, self.items(), 0
        self.draw_buttons(screen)
        for group in self.groups():
            rects = [item[3] for item in items[start : start + len(group)]]
            pill = rects[0].unionall(rects[1:]).inflate(5, 2)
            pygame.draw.rect(screen, self.theme.pill, view.rect_to_screen(pill), border_radius=3 * view.scale)
            start += len(group)
        for number, (kind, value, label, rect) in enumerate(items):
            if kind == "open":
                continue
            if number == self.focus:
                pygame.draw.rect(
                    screen, self.theme.focus, view.rect_to_screen(rect), border_radius=3 * view.scale
                )
            color = self.theme.bright if self.chosen(kind, value) else self.theme.soft
            self.text(screen, label, 7, color, center=rect.center)
        y = 70 if self.code else 108
        name = self.t(f"typing_{self.options['source']}")
        rect = self.text(screen, name, 8, self.theme.soft, center=(WIDTH / 2 + 6, y))
        center = (rect.x - 7 * view.scale, rect.centery)
        pygame.draw.circle(screen, self.theme.soft, center, round(3.6 * view.scale), max(1, view.scale // 2))
        for width in (3, 7.2):  # the lines of the globe
            oval = pygame.Rect(0, 0, round(width * view.scale), round(7.2 * view.scale))
            oval.center = center
            pygame.draw.ellipse(screen, self.theme.soft, oval, max(1, view.scale // 2))
        pygame.draw.line(
            screen,
            self.theme.soft,
            (center[0] - 3 * view.scale, center[1]),
            (center[0] + 3 * view.scale, center[1]),
        )
        best = self.app.save.best(self.key)
        if best:
            self.text(
                screen, self.t("best_speed", speed=round(best)), 7, self.theme.quiet, center=(WIDTH / 2, 234)
            )

    def draw_progress(self, screen) -> None:
        typist = self.typist
        if typist.seconds:
            left = str(math.ceil(typist.seconds - typist.time))
        else:
            left = f"{typist.index}/{len(typist.units)}"
        x, y = (CODE_LEFT, 70) if self.code else (CARET, 106)
        rect = self.text(screen, left, 12, self.theme.soft, midleft=(x, y))
        if typist.time >= 1 and self.options["live"]:
            x = self.app.view.to_world(rect.topright)[0] + 12
            self.text(
                screen, f"{typist.wpm:.0f} {self.t('typing_wpm')}", 8, self.theme.quiet, midleft=(x, y + 1)
            )

        if self.ghost and typist.time >= 1:
            self.text(screen, self.ghost_text(), 8, self.theme.quiet, midright=(WIDTH - 45, y + 1))

    def ghost_text(self) -> str:
        lead = self.lead()
        name = self.ghost.get("name") or self.t("typing_ghost_you")
        return self.t(
            "typing_ghost_ahead" if lead >= 0 else "typing_ghost_behind", count=abs(lead), name=name
        )

    def draw_words(self, screen) -> None:
        typist, size = self.typist, self.word_size
        char = self.char_width(size)
        cursor, column = self.column(), 0
        if self.ghost:
            unit, letters = self.ghost_place()
            place = sum(self.width_of(i) + 1 for i in range(unit)) + letters
            self.draw_ghost(screen, CARET + (place - self.shift) * char, LINE, size)
        for number, unit in enumerate(typist.units):
            x = CARET + (column - self.shift) * char
            if x > WIDTH:
                break
            length = self.width_of(number) + 1
            if x + length * char > 0:
                letters = [*self.look(number), (" ", self.theme.soft)]
                for i, (letter, color) in enumerate(letters):
                    self.letter(screen, letter, size, color, x + i * char, LINE, column + i == cursor)
                if number < typist.index and typist.typed[number] != unit.text:
                    line = self.app.view.rect_to_screen(
                        (round(x), LINE + size * 0.64, round((length - 1) * char), 1)
                    )
                    pygame.draw.rect(screen, self.theme.wrong, line)
            column += length
        self.fade(screen, 24, 60, left=True)
        self.fade(screen, WIDTH - 24, 60, left=False)

    def draw_ghost(self, screen, x: float, y: float, size: float) -> None:
        """The second cursor: a see-through box, so that the letters stay readable."""
        view = self.app.view
        box = view.rect_to_screen((0, y - size * 0.62, 1, size * 1.24))
        box.x, box.w = view.to_screen((x, 0))[0], round(self.char_width(size) * view.scale)
        cover = pygame.Surface(box.size, pygame.SRCALPHA)
        cover.fill((*self.theme.extra, 110))
        screen.blit(cover, box)

    def fade(self, screen, edge: int, width: int, left: bool) -> None:
        """The words come out of the dark on the right and go into it on the left."""
        view = self.app.view
        size = (width * view.scale, round(self.word_size * 1.65) * view.scale)
        look = (size, left, self.theme)
        if look not in self.fades:
            cover = pygame.Surface(size, pygame.SRCALPHA)
            for x in range(size[0]):
                share = x / size[0]
                cover.fill(
                    (*self.theme.back, round(255 * (1 - share if left else share))), (x, 0, 1, size[1])
                )
            self.fades[look] = cover
        x = edge if left else edge - width
        top = LINE - size[1] / view.scale / 2
        screen.blit(self.fades[look], view.to_screen((x, top)))
        y, height = view.to_screen((0, top))[1], size[1]
        if left:
            screen.fill(self.theme.back, (0, y, view.to_screen((edge, 0))[0], height))
        else:
            start = view.to_screen((edge, 0))[0]
            screen.fill(self.theme.back, (start, y, screen.get_width() - start, height))

    def draw_code(self, screen) -> None:
        typist, view = self.typist, self.app.view
        size, step = self.code_size_now, self.code_step
        char = self.char_width(size)
        places, cursor = self.layout()
        old = screen.get_clip()
        screen.set_clip(view.rect_to_screen((0, CODE_TOP - 9, WIDTH, CODE_HEIGHT)))
        if self.ghost:
            unit, letters = self.ghost_place()
            if unit < len(places):
                row, column = places[unit]
                y = CODE_TOP + (row - self.scroll) * step
                self.draw_ghost(screen, CODE_LEFT + (column + letters) * char, y, size)
        for number, (row, column) in enumerate(places):
            y = CODE_TOP + (row - self.scroll) * step
            if not CODE_TOP - 20 < y < CODE_TOP + CODE_HEIGHT:
                continue
            letters = [*self.look(number), (" ", self.theme.soft)]
            for i, (letter, color) in enumerate(letters):
                x, caret = CODE_LEFT + (column + i) * char, (row, column + i) == cursor
                self.letter(screen, letter, size, color, x, y, caret)
            if number >= typist.index and typist.units[number].end == "\n":
                here = (row, column + len(letters) - 1) == cursor
                self.enter_sign(
                    screen,
                    CODE_LEFT + (column + len(letters) - 1) * char,
                    y,
                    self.theme.soft if here else self.theme.quiet,
                )
        screen.set_clip(old)

    def enter_sign(self, screen, x: float, y: float, color) -> None:
        """The bent arrow at the end of a line. It is drawn, because some fonts do not have it."""
        points = [(x + 5, y - 3), (x + 5, y + 1), (x + 1.5, y + 1)]
        points = [self.app.view.to_screen(p) for p in points]
        pygame.draw.lines(screen, color, False, points, max(1, self.app.view.scale // 2))
        head = [(x + 0.5, y + 1), (x + 2.5, y - 1), (x + 2.5, y + 3)]
        pygame.draw.polygon(screen, color, [self.app.view.to_screen(p) for p in head])

    # --- the result -----------------------------------------------------------------------
    def draw_result(self, screen) -> None:
        typist = self.typist
        for y, name, value in (
            (44, self.t("typing_wpm"), f"{typist.wpm:.0f}"),
            (92, self.t("typing_accuracy"), f"{typist.accuracy:.0f}%"),
        ):
            self.text(screen, name, 11, self.theme.soft, topleft=(26, y))
            self.text(screen, value, 24, self.theme.bright, topleft=(26, y + 11))
        if self.record:
            self.text(screen, self.t("typing_record"), 8, self.theme.bright, topleft=(26, 144))
        else:
            best = self.app.save.best(self.key)
            self.text(screen, self.t("best_speed", speed=round(best)), 8, self.theme.quiet, topleft=(26, 144))
        self.draw_chart(screen, pygame.Rect(128, 50, 318, 92))
        kind = f"{self.t(f'typing_{self.options["source"]}')}, {self.t(f'typing_{self.options["kind"]}')}"
        facts = [
            (self.t("typing_test"), f"{kind} {self.amount}"),
            (self.t("typing_raw"), f"{typist.raw:.0f}"),
            (self.t("typing_letters"), "/".join(map(str, typist.letters()))),
            (self.t("typing_time"), f"{typist.time:.0f} s"),
        ]
        for (name, value), x in zip(facts, (26, 190, 262, 420), strict=True):
            self.text(screen, name, 7, self.theme.soft, topleft=(x, 172))
            self.text(screen, value, 9, self.theme.bright, topleft=(x, 183))
        self.text(screen, self.t("typing_letters_help"), 6, self.theme.quiet, topleft=(262, 196))
        if self.gained:
            text = self.t("xp_gain", xp=self.gained)
            self.text(screen, text, 9, self.theme.bright, center=(WIDTH // 2, 220))
        self.draw_keys(screen, [("tab", "typing_new"), *self.KEYS])

    def draw_chart(self, screen, rect: pygame.Rect) -> None:
        """The speed over time: bright what counts, dark every second on its own, red the mistakes."""
        view, samples = self.app.view, self.typist.samples
        top = max(20, *(max(speed, burst) for speed, burst, _ in samples))
        top = math.ceil(top / 20) * 20

        def spot(number: int, value: float) -> tuple[int, int]:
            x = rect.x + rect.w * (number / max(1, len(samples) - 1))
            return view.to_screen((x, rect.bottom - rect.h * min(1, value / top)))

        for i in range(5):
            y = rect.bottom - rect.h * i / 4
            pygame.draw.line(
                screen, self.theme.pill, view.to_screen((rect.x, y)), view.to_screen((rect.right, y))
            )
            self.text(screen, f"{top * i / 4:.0f}", 6, self.theme.quiet, midright=(rect.x - 5, y))
        step = max(1, math.ceil(len(samples) / 10))
        for number in range(0, len(samples), step):
            x = rect.x + rect.w * (number / max(1, len(samples) - 1))
            self.text(screen, str(number + 1), 6, self.theme.quiet, midtop=(x, rect.bottom + 4))
        for column, color in ((1, self.theme.quiet), (0, self.theme.soft)):
            points = [spot(number, sample[column]) for number, sample in enumerate(samples)]
            if len(points) > 1:
                pygame.draw.lines(screen, color, False, points, max(2, view.scale // 2))
            for point in points if column == 0 else ():
                pygame.draw.circle(screen, color, point, view.scale)
        for number, (_, burst, bad) in enumerate(samples):
            if bad:
                x, y = spot(number, burst)
                s = round(1.5 * view.scale)
                pygame.draw.line(
                    screen, self.theme.wrong, (x - s, y - s), (x + s, y + s), max(1, view.scale // 2)
                )
                pygame.draw.line(
                    screen, self.theme.wrong, (x - s, y + s), (x + s, y - s), max(1, view.scale // 2)
                )
