"""The mini-games that belong to certain chapters. Their rules live in pyquest/games/rules.py."""

import ast
import json
import math
import random
import tempfile

import pygame

from pyquest import settings
from pyquest.games import judge, rules
from pyquest.runner.checks import Messages
from pyquest.runner.process import Process
from pyquest.runner.python import HERE, command, find_python
from pyquest.states.base import HEIGHT, WIDTH
from pyquest.states.game import GameState
from pyquest.ui.editor import Editor
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_bar, draw_panel

FLOOR = HEIGHT - 48
BIN_COLORS = ((110, 190, 255), (120, 214, 130), (255, 150, 170), (255, 204, 92))


class SorterState(GameState):
    name, help = "sorter", "help_sorter"

    def begin_round(self):
        spec = self.chapter.games["sorter"]
        values = spec[self.seed % len(spec)]["values"]
        self.round = rules.Sorter(values, self.seed, self.calm)
        if self.coach:  # the values wait, and they come in the order of the tutorial
            self.round.values, self.round.speed = values, 0.0

    def score(self):
        return self.round.right, len(self.round.values)

    def review(self):
        return [f"`{v}` → `{self.round.type_of(v)}`" for v in self.round.missed]

    def play_handle(self, event):
        if self.pressed(event, pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            self.round.move(-1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1)
            self.sound("move")
        elif self.pressed(event, pygame.K_DOWN, pygame.K_s, pygame.K_SPACE):
            self.round.drop()

    @staticmethod
    def lane_x(lane: int) -> int:
        return 96 + lane * 96

    def play_update(self, dt):
        if self.feedback or not self.round.update(dt):
            return
        value, lane, correct = self.round.last
        if correct:
            self.sound("coin")
            self.burst(self.lane_x(lane), FLOOR - 24, BIN_COLORS[lane])
            if self.round.over:
                self.end(True)
        else:
            self.sound("crack")
            self.respond(False, self.explain(value))

    def explain(self, value: str) -> str:
        kind = self.round.type_of(value)
        reason = {
            "str": (
                "the quotes make it text, whatever is inside",
                "die Anführungszeichen machen Text daraus",
            ),
            "float": (
                "the dot (or the e) makes it a decimal number",
                "der Punkt (oder das e) macht eine Kommazahl",
            ),
            "bool": (
                "True and False without quotes are truth values",
                "True und False ohne Anführungszeichen sind Wahrheitswerte",
            ),
            "int": ("a whole number without a dot", "eine ganze Zahl ohne Punkt"),
        }[kind]
        return f"`{value}` → `{kind}`: {reason[self.app.texts.language == 'de']}."

    def after_feedback(self):
        self.feedback = None
        if self.round.over:
            self.end(self.round.won)

    def play_world(self, world):
        shapes = (
            pygame.Rect(-30, -26, 60, 26),
            pygame.Rect(-26, -30, 52, 30),
            pygame.Rect(-34, -22, 68, 22),
            pygame.Rect(-22, -34, 44, 34),
        )
        for lane, color in enumerate(BIN_COLORS):
            x = self.lane_x(lane)
            if lane == self.round.lane and not self.feedback:
                pygame.draw.rect(world, (255, 255, 255), (x - 40, 30, 80, FLOOR - 30), 1, border_radius=3)
            draw_panel(world, shapes[lane].move(x, FLOOR + 4), settings.PANEL, color)
            pygame.draw.rect(world, color, shapes[lane].move(x, FLOOR + 4).inflate(-6, 0).move(0, 0), 1)
        if not self.round.over and not self.feedback:
            width = 14 + len(self.round.value) * 6
            y = 34 + self.round.height * (FLOOR - 66)
            draw_panel(
                world,
                (self.lane_x(self.round.lane) - width / 2, y, width, 18),
                settings.PANEL_DARK,
                settings.ACCENT,
            )
        draw_bar(world, (330, 10, 140, 6), self.round.index / len(self.round.values))

    def play_screen(self, screen):
        for lane, name in enumerate(rules.TYPES):
            self.text(screen, name, 9, BIN_COLORS[lane], center=(self.lane_x(lane), FLOOR - 8))
        if not self.round.over and not self.feedback:
            y = 34 + self.round.height * (FLOOR - 66)
            self.text(screen, self.round.value, 9, center=(self.lane_x(self.round.lane), y + 9))


class WeightState(GameState):
    name, help = "weight", "help_weight"

    def begin_round(self):
        expressions = [e for spec in self.chapter.games["weight"] for e in spec["expressions"]]
        self.round = rules.Weight(expressions)
        self.next_task()

    def next_task(self):
        self.load, self.plate, self.lift, self.empty = [], 1, 0.0, False

    def review(self):
        return [f"`{'` → `'.join(rules.steps(e))}`" for e in self.round.missed]

    def play_handle(self, event):
        if self.pressed(event, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
            step = -1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1
            self.plate = (self.plate + step) % len(rules.PLATES)
            self.sound("move")
        elif self.pressed(event, pygame.K_UP, pygame.K_w) and len(self.load) < 14:
            self.load.append(rules.PLATES[self.plate])
            self.empty = False
            self.sound("place")
        elif self.pressed(event, pygame.K_DOWN, pygame.K_s) and rules.PLATES[self.plate] in self.load:
            self.load.remove(rules.PLATES[self.plate])
            self.sound("switch")
        elif self.is_enter(event) and not self.load:
            self.empty = True  # lifting an empty bar costs no heart, it only explains what to do
            self.sound("wrong")
        elif self.is_enter(event):
            self.lift_bar()

    def lift_bar(self) -> None:
        expression = self.round.task
        correct = self.round.answer(sum(self.load))
        path = f"`{'` → `'.join(rules.steps(expression))}`"
        if not correct:
            need = rules.plates_for(rules.evaluate(ast.parse(expression, mode="eval")))
            texts = {"load": rules.total(self.load), "need": rules.total(need)}
            path = f"{path}\n{self.t('weight_wrong', **texts)}"
        answer = repr(rules.evaluate(ast.parse(expression, mode="eval")))
        question = {"id": expression, "kind": "value", "code": expression, "answer": answer, "why": {}}
        self.respond(correct, path, (question, f"{sum(self.load):g}"))

    def play_update(self, dt):
        self.lift = min(1.0, self.lift + dt * 3) if self.feedback else 0.0

    def play_world(self, world):
        hero = pygame.transform.scale_by(self.app.art.character("FighterRed", "down"), 4)
        up = self.lift * 58 if self.feedback and self.feedback[0] else self.lift * 6
        for x in range(144, 336, 16):  # the stage
            for y in range(FLOOR - 48, FLOOR, 16):
                world.blit(self.app.art.tile("town", 73), (x, y))
        pygame.draw.rect(world, settings.PANEL_EDGE, (142, 174, 196, 6))
        pygame.draw.rect(world, (63, 38, 49), (142, 174, 196, FLOOR - 173), 1)
        world.blit(hero, (WIDTH // 2 - 32, 116))
        tilt = 0 if not self.feedback or self.feedback[0] else self.lift * 22
        y = 174 - up
        left, right = (120, y - tilt), (360, y + tilt)
        pygame.draw.line(world, (220, 220, 235), left, right, 3)
        for number, weight in enumerate(sorted(self.load, reverse=True)):
            side, place = number % 2, number // 2
            x = 150 - place * 7 if side == 0 else 330 + place * 7
            height = 14 + rules.PLATES.index(weight) * 6
            spot = y + (x - 240) / 120 * tilt
            pygame.draw.rect(
                world, BIN_COLORS[rules.PLATES.index(weight) % 4], (x - 3, spot - height / 2, 6, height)
            )
            pygame.draw.rect(world, (30, 24, 40), (x - 3, spot - height / 2, 6, height), 1)
        draw_panel(world, (110, 26, 260, 34))
        for i in range(len(rules.PLATES)):
            draw_panel(
                world,
                (96 + i * 49, 72, 43, 24),
                settings.PANEL,
                settings.ACCENT if i == self.plate else settings.PANEL_EDGE,
            )
        draw_bar(world, (330, 10, 140, 6), self.round.index / len(self.round.tasks))

    def play_screen(self, screen):
        self.code(
            screen, self.round.task, (WIDTH / 2 - len(self.round.task) * self.char_width(14) / 2, 33), 14
        )
        for i, plate in enumerate(rules.PLATES):
            count = self.load.count(plate)
            self.text(
                screen,
                f"{plate:g}" + (f" x{count}" if count else ""),
                8.5,
                settings.ACCENT if i == self.plate else settings.TEXT,
                center=(117 + i * 49, 84),
            )
        if not self.feedback:
            color = settings.BAD if self.empty else settings.TEXT
            text = self.t("weight_load", load=rules.total(self.load)) if self.load else self.t("weight_empty")
            self.strip(screen, text, 107, 8, color)


class TypedState(GameState):
    """Games in which the answer is typed on a line at the bottom."""

    help = "type_answer"

    def next_task(self):
        self.entry = Entry()

    def play_handle(self, event):
        if self.is_enter(event):
            if self.entry.text.strip():
                task = self.round.task
                self.respond(self.round.answer(self.entry.text), self.explain(task))
        else:
            self.entry.handle(event)

    def explain(self, task) -> str:
        return self.t("answer_was", answer=f"`{task['value']}`")

    def source(self, task) -> str:
        """The whole program that a task belongs to."""
        return ""

    @property
    def program(self) -> str:
        """It can be watched after its last question. Before, that would give away the next answers."""
        tasks, place = self.round.tasks, self.round.index
        code = self.source(tasks[place])
        more = place + 1 < len(tasks) and self.source(tasks[place + 1]) == code
        return "" if more and self.round.lives else code

    def play_world(self, world):
        self.answer_box(world, 226)
        draw_bar(world, (330, 10, 140, 6), self.round.index / len(self.round.tasks))

    def play_screen(self, screen):
        if not self.feedback:
            self.entry.draw(self, screen, (96, 226, 288, 18), 9)


class TraceState(TypedState):
    name = "trace"

    def source(self, task):
        return task["code"]

    def begin_round(self):
        specs = self.chapter.games["trace"]
        start = self.seed % len(specs)
        chosen = [specs[(start + i) % len(specs)]["code"] for i in range(min(2, len(specs)))]
        self.round = rules.Trace(chosen)
        self.next_task()

    def explain(self, task):
        return self.t("answer_was", answer=f"`{task['value']}`")

    def review(self):
        return [
            f"{self.t('trace_ask', line=m['line'], name=m['name'] or 'print')} `{m['value']}`"
            for m in self.round.missed
        ]

    def play_world(self, world):
        super().play_world(world)
        draw_panel(world, (14, 26, 288, 176))
        draw_panel(world, (308, 26, 162, 176))
        task = self.round.task
        for row, name in enumerate(list(task["before"])[-8:]):
            draw_panel(
                world,
                (316, 44 + row * 19, 146, 17),
                settings.PANEL_DARK,
                settings.ACCENT if name == task["name"] else settings.PANEL_EDGE,
            )

    def play_screen(self, screen):
        super().play_screen(screen)
        task = self.round.task
        self.code(
            screen, task["code"], (24, 32), self.code_size(task["code"], 272, 166), mark=task["line"] - 1
        )
        self.text(
            screen,
            "Variables" if self.app.texts.language == "en" else "Variablen",
            8,
            settings.ACCENT,
            topleft=(316, 31),
        )
        for row, (name, value) in enumerate(list(task["before"].items())[-8:]):
            self.text(screen, f"{name} = {value}"[:36], 7.5, midleft=(321, 52 + row * 19))
        ask = (
            self.t("trace_out", line=task["line"])
            if task["name"] is None
            else self.t("trace_ask", line=task["line"], name=task["name"])
        )
        if not self.feedback:
            self.strip(screen, ask, 214, 9, settings.INFO)


class PathState(TypedState):
    name = "path"

    def begin_round(self):
        tasks = [
            {"name": spec["name"], "data": spec["data"], **goal}
            for spec in self.chapter.games["path"]
            for goal in spec["goals"]
        ]
        self.round = rules.Paths(tasks)
        self.next_task()

    def explain(self, task):
        return self.t("answer_was", answer=f"`{task['path']}`")

    def review(self):
        return [f"{self.pick(m['target'])}: `{m['path']}`" for m in self.round.missed]

    def play_world(self, world):
        super().play_world(world)
        draw_panel(world, (30, 26, 420, 160))
        share = (self.time * 0.25) % 1
        world.blit(self.app.art.icon("factory:73"), (40 + share * 390, 188))

    def play_screen(self, screen):
        super().play_screen(screen)
        task = self.round.task
        code = f"{task['name']} = {task['data']}"
        self.code(screen, code, (42, 34), self.code_size(code, 400, 146))
        if not self.feedback:
            self.strip(screen, self.t("path_ask", target=self.pick(task["target"])), 214, 9, settings.INFO)


class StackState(TypedState):
    name = "stack"

    def source(self, task):
        return f"{task['spec']['code']}\n\nprint({task['spec']['call']})"

    def begin_round(self):
        self.round = rules.Stack(self.chapter.games["stack"])
        self.next_task()

    def play_world(self, world):
        super().play_world(world)
        draw_panel(world, (14, 26, 250, 120))
        draw_panel(world, (14, 152, 250, 40), settings.PANEL_DARK)
        tower = self.round.task["tower"]
        for row, _ in enumerate(tower[-8:]):
            top = row == len(tower[-8:]) - 1
            draw_panel(
                world,
                (290, 186 - row * 20, 160, 18),
                settings.PANEL,
                settings.ACCENT if top else settings.PANEL_EDGE,
            )

    def play_screen(self, screen):
        super().play_screen(screen)
        task = self.round.task
        self.code(screen, task["spec"]["code"], (24, 32), self.code_size(task["spec"]["code"], 234, 110))
        for row, frame in enumerate(task["tower"][-8:]):
            self.text(screen, f"{task['spec']['function']}({frame})"[:34], 8, center=(370, 195 - row * 20))
        if not self.feedback:
            self.rich(screen, self.t(f"stack_{task['kind']}"), (22, 158, 236, 32), 8.5, settings.INFO)


class SliceState(GameState):
    name, help = "slice", "help_slice"

    def begin_round(self):
        tasks = [
            {"data": ast.literal_eval(spec["data"]), "slice": s}
            for spec in self.chapter.games["slice"]
            for s in spec["slices"]
        ]
        self.round = rules.Slices(tasks)
        self.next_task()

    def next_task(self):
        self.aim, self.marked = 0, set()

    def play_handle(self, event):
        count = len(self.round.task["data"])
        if self.pressed(event, pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            self.aim = (self.aim + (-1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1)) % count
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE, pygame.K_UP):
            self.marked ^= {self.aim}
            self.sound("place")
        elif self.is_enter(event):
            self.shoot()

    def shoot(self) -> None:
        task = self.round.task
        correct = self.round.answer(self.marked)
        for position in self.marked if correct else ():
            self.burst(self.crate_x(position), 140)
        data = task["data"]
        value = eval(f"data[{task['slice']}]", {"data": data})  # noqa: S307 (text of the course itself)
        self.sound("shot")
        code = f"data = {data!r}\ndata[{task['slice']}]"
        question = {"id": code, "kind": "value", "code": code, "answer": repr(value), "why": {}}
        found = [data[position] for position in sorted(self.marked)]
        given = "".join(found) if isinstance(data, str) else found
        if ":" not in task["slice"] and len(found) == 1:
            given = found[0]
        self.respond(correct, f"`data[{task['slice']}]` → `{value!r}`", (question, repr(given)))

    def crate_x(self, position: int) -> float:
        count = len(self.round.task["data"])
        return WIDTH / 2 + (position - (count - 1) / 2) * min(44, 440 / count)

    def review(self):
        return [f"`{m['data']!r}[{m['slice']}]`: {self.round.wanted(m)}" for m in self.round.missed]

    def play_world(self, world):
        draw_panel(world, (110, 30, 260, 34))
        wanted = self.round.wanted(self.round.task) if self.feedback else ()
        for position in range(len(self.round.task["data"])):
            x = self.crate_x(position)
            color = settings.ACCENT if position in self.marked else settings.PANEL_EDGE
            if position in wanted:
                color = settings.GOOD
            draw_panel(world, (x - 18, 122 - 4 * (position in self.marked), 36, 32), settings.PANEL, color)
        x = self.crate_x(self.aim)
        hero = pygame.transform.scale_by(self.app.art.character("Hunter", "up"), 2)
        world.blit(hero, (x - 16, FLOOR - 30))
        pygame.draw.polygon(world, settings.ACCENT, [(x - 4, 108), (x + 4, 108), (x, 114)])
        draw_bar(world, (330, 10, 140, 6), self.round.index / len(self.round.tasks))

    def play_screen(self, screen):
        task = self.round.task
        text = f"data[{task['slice']}]"
        self.code(screen, text, (WIDTH / 2 - len(text) * self.char_width(14) / 2, 38), 14)
        is_text = isinstance(task["data"], str)
        self.strip(screen, "data = " + (repr(task["data"]) if is_text else "[...]"), 78, 8, settings.TEXT)
        for position, value in enumerate(task["data"]):
            y = 138 - 4 * (position in self.marked)
            self.text(
                screen,
                str(value) if not is_text else repr(value)[1:-1],
                8.5,
                center=(self.crate_x(position), y),
            )
        if self.feedback:
            for position in range(len(task["data"])):
                self.text(screen, str(position), 7, settings.INFO, center=(self.crate_x(position), 164))


class ScopeState(GameState):
    name, help = "scope", "help_scope"

    def begin_round(self):
        tasks = [
            {"code": spec["code"], "line": line, "name": name, "answer": answer}
            for spec in self.chapter.games["scope"]
            for line, name, answer in spec["asks"]
        ]
        self.round = rules.Scopes(tasks)
        self.next_task()

    def next_task(self):
        self.choice = 0

    def play_handle(self, event):
        if self.pressed(event, pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.choice = (self.choice + (-1 if event.key in (pygame.K_UP, pygame.K_w) else 1)) % len(
                rules.SCOPES
            )
            self.sound("move")
        elif self.is_enter(event):
            task = self.round.task
            correct = self.round.answer(rules.SCOPES[self.choice])
            self.respond(correct, self.t("answer_was", answer=self.t(task["answer"])))

    def review(self):
        return [
            f"{self.t('scope_ask', line=m['line'], name=m['name'])} {self.t(m['answer'])}"
            for m in self.round.missed
        ]

    def play_world(self, world):
        draw_panel(world, (14, 26, 260, 156))
        draw_panel(world, (286, 29, 180, 19), settings.PANEL_DARK)
        for i in range(len(rules.SCOPES)):
            draw_panel(
                world,
                (286, 52 + i * 25, 180, 21),
                settings.PANEL,
                settings.ACCENT if i == self.choice else settings.PANEL_EDGE,
            )
        draw_bar(world, (330, 10, 140, 6), self.round.index / len(self.round.tasks))

    def play_screen(self, screen):
        task = self.round.task
        self.code(
            screen, task["code"], (26, 32), self.code_size(task["code"], 242, 146), mark=task["line"] - 1
        )
        self.text(
            screen,
            self.t("scope_ask", line=task["line"], name=task["name"]),
            8,
            settings.INFO,
            midleft=(293, 39),
        )
        for i, scope in enumerate(rules.SCOPES):
            self.text(
                screen,
                self.t(scope),
                7.5,
                settings.TEXT if i == self.choice else settings.DIM,
                midleft=(294, 62 + i * 25),
            )


class ErrorsState(GameState):
    """A program crashes: find the line, name the error and choose the repair."""

    name, help = "errors", "help_scope"
    COUNT = 4  # programs in one round
    CODE = pygame.Rect(10, 26, 256, 124)
    REPORT = pygame.Rect(270, 26, 200, 124)
    ROW = 17

    def rules_text(self):
        return "\n".join(f"- {self.t(f'errors_rule_{number}')}" for number in (1, 2, 3, 4))

    def begin_round(self):
        specs = self.chapter.games["errors"][:]
        random.Random(self.seed).shuffle(specs)
        order = 99 if self.chapter.id == "arcade" else self.chapter.order
        self.round = rules.Errors(specs[: self.COUNT], self.seed, judge.crash, order)
        self.next_task()

    def next_task(self):
        self.choice = 0

    @property
    def program(self) -> str:
        task = self.round.task
        return task["spec"]["code"] if task["step"] == "fix" else ""

    def option_rect(self, row: int) -> pygame.Rect:
        return pygame.Rect(10, 170 + row * (self.ROW + 1), 460, self.ROW)

    def play_handle(self, event):
        task = self.round.task
        if self.pressed(event, pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            step = -1 if event.key in (pygame.K_UP, pygame.K_w) else 1
            self.choice = (self.choice + step) % len(task["options"])
            self.sound("move")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and task["step"] != "line":
            for row in range(len(task["options"])):
                if self.option_rect(row).collidepoint(self.app.view.to_world(event.pos)):
                    self.choice = row
                    self.answer(task)
                    break
        elif self.is_enter(event):
            self.answer(task)

    def answer(self, task) -> None:
        correct = self.round.answer(task["options"][self.choice])
        self.respond(correct, self.explain(task))

    def explain(self, task) -> str:
        if task["step"] == "line":
            line = task["spec"]["code"].split("\n")[task["line"] - 1].strip()
            return self.t("errors_line_was", line=task["line"], code=line)
        if task["step"] == "kind":
            why = self.app.texts.explain_error(f"{task['kind']}:") or ""
            return f"`{task['kind']}: {task['message'][:70]}`\n{why}"
        text = self.t(
            "errors_fix_was", line=task["spec"].get("at", task["line"]), code=task["answer"].strip()
        )
        return f"{text}\n{self.pick(task['spec']['why'])}"

    def review(self):
        found = []
        for task in self.round.missed:
            code = task["spec"]["code"].split("\n")[task["line"] - 1].strip()
            found.append(f"`{code}` → `{task['kind']}`")
        return list(dict.fromkeys(found))[:5]

    def play_world(self, world):
        task = self.round.task
        draw_panel(world, self.CODE)
        draw_panel(world, self.REPORT, settings.PANEL_DARK, settings.BAD)
        size, y = self.code_place(task)
        marked = self.choice if task["step"] == "line" and not self.feedback else task["line"] - 1
        color = settings.PANEL_EDGE if task["step"] == "line" and not self.feedback else (110, 48, 62)
        bar = (self.CODE.x + 4, y + marked * size * 1.35, self.CODE.w - 8, size * 1.35)
        pygame.draw.rect(world, color, bar, border_radius=1)
        if task["step"] != "line" and not self.feedback:
            for row in range(len(task["options"])):
                edge = settings.ACCENT if row == self.choice else settings.PANEL_EDGE
                draw_panel(world, self.option_rect(row), settings.PANEL, edge)
        draw_bar(world, (330, 10, 140, 6), self.round.index / len(self.round.tasks))

    def code_place(self, task) -> tuple[float, float]:
        return self.code_size(task["spec"]["code"], self.CODE.w - 30, self.CODE.h - 12, 8), self.CODE.y + 7

    def play_screen(self, screen):
        task, code = self.round.task, self.round.task["spec"]["code"]
        size, y = self.code_place(task)
        self.code(screen, code, (self.CODE.x + 22, y), size)
        for number in range(code.count("\n") + 1):
            place = (self.CODE.x + 17, y + number * size * 1.35)
            self.text(screen, str(number + 1), size * 0.85, settings.DIM, topright=place)
        self.rich(screen, self.report(task), self.REPORT.inflate(-14, -12), 7.5)
        if self.feedback:
            return
        ask = self.t(f"errors_ask_{task['step']}", line=task["spec"].get("at", task["line"]))
        self.strip(screen, ask, 159, 8.5, settings.INFO)
        if task["step"] == "line":
            return
        for row, option in enumerate(task["options"]):
            rect = self.option_rect(row)
            if task["step"] == "kind":
                color = settings.TEXT if row == self.choice else settings.DIM
                self.text(screen, option, 8, color, midleft=(rect.x + 8, rect.centery))
            else:
                fits = self.code_size(option.strip(), rect.w - 16, 100, 8)
                self.code(screen, option.strip(), (rect.x + 8, rect.centery - fits * 0.62), fits)

    def report(self, task) -> str:
        """What Python says. What is still being asked is hidden."""
        place = self.t("errors_place", line="?" if task["step"] == "line" else task["line"])
        kind = task["kind"] if task["step"] == "fix" else "?????"
        if task["step"] == "line":
            return f"**{self.t('errors_report')}**\n\n{place}\n\n`?????`"
        message = task["message"].replace("`", "'")[:110]
        return f"**{self.t('errors_report')}**\n\n{place}\n\n`{kind}:` {message}"


class FlowState(GameState):
    name, help = "flow", "help_flow"

    def begin_round(self):
        specs = self.chapter.games["flow"]
        self.round = rules.Flow(specs[self.seed % len(specs)], self.seed)
        self.slot, self.note, self.bad = 0, "", set()

    def score(self):
        return self.round.right, len(self.round.slots)

    def play_handle(self, event):
        count = len(self.round.slots)
        if self.pressed(event, pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.slot = (self.slot + (-1 if event.key in (pygame.K_UP, pygame.K_w) else 1)) % count
            self.sound("move")
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            step = -1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1
            self.round.turn(self.slot, step)
            self.slot = (self.slot + step) % count  # stay with the block that is being carried
            self.bad.clear()
            self.sound("place")
        elif self.is_enter(event):
            wrong = self.round.test()
            self.bad = set(self.round.wrong())
            self.note = self.t("flow_wrong", count=wrong) if wrong else ""
            self.sound("wrong" if wrong else "right")
            if wrong:
                self.hurt()
            if self.round.over:
                self.end(self.round.won)

    @staticmethod
    def box(node) -> pygame.Rect:
        rect = pygame.Rect(0, 0, node.get("w", 126), 20)
        rect.center = (node["x"], node["y"])
        return rect

    def play_world(self, world):
        nodes = self.round.nodes
        for edge in self.round.spec["edges"]:
            points = [self.box(nodes[edge[0]]), self.box(nodes[edge[1]])]
            start, end = points[0], points[1]
            if abs(start.centery - end.centery) < 6:
                a = (start.right if end.x > start.x else start.left, start.centery)
                b = (end.left if end.x > start.x else end.right, end.centery)
                path = [a, b]
            elif end.centery > start.centery:
                path = [
                    start.midbottom,
                    (start.centerx, (start.bottom + end.top) // 2),
                    (end.centerx, (start.bottom + end.top) // 2),
                    end.midtop,
                ]
            else:  # a loop back upwards runs around the outside
                side = edge[3] if len(edge) > 3 else 20
                path = [start.midleft, (side, start.centery), (side, end.centery), end.midleft]
            pygame.draw.lines(world, (250, 240, 220), False, path, 1)
            x, y = path[-1]
            dx, dy = x - path[-2][0], y - path[-2][1]
            head = (
                [(x, y), (x - 3, y - 4), (x + 3, y - 4)]
                if dy > 0
                else [(x, y), (x - 4 * (1 if dx > 0 else -1), y - 3), (x - 4 * (1 if dx > 0 else -1), y + 3)]
            )
            pygame.draw.polygon(world, (250, 240, 220), head)
        for node in nodes:
            rect, fixed = self.box(node), node.get("fixed")
            number = None if fixed else self.round.slots.index(node)
            edge = settings.PANEL_EDGE if fixed else settings.ACCENT if number == self.slot else settings.DIM
            if number in self.bad:
                edge = settings.BAD
            if node["kind"] == "ask":
                points = [
                    (rect.left, rect.centery),
                    (rect.left + 9, rect.top - 2),
                    (rect.right - 9, rect.top - 2),
                    (rect.right, rect.centery),
                    (rect.right - 9, rect.bottom + 2),
                    (rect.left + 9, rect.bottom + 2),
                ]
                pygame.draw.polygon(world, settings.PANEL_DARK if fixed else settings.PANEL, points)
                pygame.draw.polygon(world, edge, points, 1)
            else:
                draw_panel(world, rect, settings.PANEL_DARK if fixed else settings.PANEL, edge)

    def play_screen(self, screen):
        nodes = self.round.nodes
        for node in nodes:
            shown = (
                node
                if node.get("fixed")
                else self.round.blocks[self.round.placed[self.round.slots.index(node)]]
            )
            self.text(
                screen,
                self.pick(shown["text"]),
                7,
                settings.DIM if node.get("fixed") else settings.TEXT,
                center=(node["x"], node["y"]),
            )
        for edge in self.round.spec["edges"]:
            if len(edge) > 2 and edge[2]:
                start, end = nodes[edge[0]], nodes[edge[1]]
                word = {"yes": {"en": "yes", "de": "ja"}, "no": {"en": "no", "de": "nein"}}[edge[2]]
                same = end["y"] < start["y"] + 6  # this arrow leaves at the side, not at the bottom
                box = self.box(start)
                place = (
                    (box.right + 10 if end["x"] > start["x"] else box.left - 10, start["y"] - 7)
                    if same
                    else (start["x"] + 4, box.bottom + 7)
                )
                self.text(
                    screen, self.pick(word), 7, settings.INFO, **{"center" if same else "midleft": place}
                )
        self.text(screen, self.note, 8, settings.BAD, midright=(WIDTH - 8, 12))


class LinesState(GameState):
    name, help = "lines", "help_lines"
    key_repeat = True

    def begin_round(self):
        specs = self.chapter.games["lines"]
        self.spec = specs[self.seed % len(specs)]
        self.round = rules.Lines(self.spec["code"], self.seed)
        self.row, self.output, self.process = 0, None, None

    def score(self):
        return int(self.round.solved), 1

    def review(self):
        return [] if self.round.solved else [f"`{line}`" for line in self.spec["code"].split("\n")[:7]]

    def close(self):
        if getattr(self, "process", None):
            self.process.stop()

    def play_handle(self, event):
        if event.type != pygame.KEYDOWN or self.process:
            return
        shift = getattr(event, "mod", 0) & pygame.KMOD_SHIFT
        if event.key in (pygame.K_UP, pygame.K_DOWN):
            step = -1 if event.key == pygame.K_UP else 1
            if shift:
                self.row = self.round.move(self.row, step)
                self.sound("place")
            else:
                self.row = (self.row + step) % len(self.round.lines)
                self.sound("move")
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.round.indent(self.row, -1 if event.key == pygame.K_LEFT else 1)
            self.sound("switch")
        elif self.is_enter(event):
            python = find_python(self.app.save.options["python"])
            self.output = ""
            self.process = Process(
                [python, "-X", "utf8", "-E", "-s", "-c", self.round.program], tempfile.gettempdir(), 5, ""
            )

    def play_update(self, dt):
        if not self.process:
            return
        ended = not self.process.running
        for kind, text in self.process.poll():
            if kind == "out" or self.output.count("\n") < 12:
                self.output += text
        if ended:
            self.process = None
            solved = self.round.judge(self.output, self.spec["output"])
            errors = [line for line in self.output.strip().split("\n") if "Error" in line]
            if errors:
                self.output = errors[-1]
            self.sound("right" if solved else "wrong")
            if not solved:
                self.hurt()
            if self.round.over:
                self.end(self.round.won)

    def play_world(self, world):
        draw_panel(world, (14, 26, 290, 216))
        draw_panel(world, (310, 26, 160, 104))
        draw_panel(world, (310, 136, 160, 106))
        for row in range(len(self.round.lines)):
            color = settings.ACCENT if row == self.row else settings.PANEL_EDGE
            x = 22 + self.round.indents[row] * 18
            draw_panel(world, (x, 34 + row * 17, 296 - x, 15), settings.PANEL_DARK, color)

    def play_screen(self, screen):
        for row, line in enumerate(self.round.lines):
            self.code(screen, line, (28 + self.round.indents[row] * 18, 36 + row * 17), 8)
        for y, key, text in ((26, "wanted", self.spec["output"]), (136, "got", self.output or "")):
            self.text(screen, self.t(key), 8, settings.ACCENT, topleft=(318, y + 5))
            for number, line in enumerate(text.strip().split("\n")[:7]):
                self.text(screen, line[:36], 7.5, topleft=(318, y + 19 + number * 11))


def trouble(app, messages) -> str:
    """The last line of an error and its explanation, or an empty text."""
    english = app.texts.language == "en"
    if messages.process.timed_out:
        return "Timeout: endless loop?" if english else "Zeitlimit: Endlosschleife?"
    lines = messages.errors.strip().splitlines()
    if not lines:
        return ""
    line = next(
        (
            x.split("line ")[1].split(",")[0].strip()
            for x in reversed(lines)
            if '"your ' in x and "line " in x
        ),
        "",
    )
    place = f" ({'line' if english else 'Zeile'} {line})" if line else ""
    return f"`{lines[-1]}`{place}\n{app.texts.explain_error(messages.errors) or ''}"


class EditorGame(GameState):
    """Games in which the player writes code: Code Machine and Test Trap."""

    key_repeat = True
    EDITOR = pygame.Rect(12, 44, 240, 196)

    def begin_round(self):
        self.levels, self.level = self.chapter.games[self.name], 0
        self.round = self
        self.start_level()

    def start_level(self):
        self.spec = self.levels[self.level]
        self.editor = Editor(self.spec["starter"])
        self.editor.move(pygame.K_END, True)
        self.messages, self.events, self.note, self.solved = None, [], "", False

    @property
    def won(self):
        return self.solved

    @property
    def over(self):
        return self.phase != "play"

    def score(self):
        return self.level + self.solved, len(self.levels)

    def close(self):
        if getattr(self, "messages", None):
            self.messages.process.stop()

    def play_handle(self, event):
        if self.pressed(event, pygame.K_F5) and not self.messages:
            self.sound("ok")
            self.start_code()
        elif self.pressed(event, pygame.K_F1):
            self.note = ""
        elif not self.messages:
            self.editor.handle(event)

    def launch(self, script: str, job: dict) -> None:
        python = find_python(self.app.save.options["python"])
        self.events, self.note = [], ""
        self.messages = Messages(command(python, HERE / script), tempfile.gettempdir(), 6, json.dumps(job))

    def trouble(self) -> str:
        return trouble(self.app, self.messages)

    def level_done(self):
        self.solved = True
        self.respond(True, self.t("machine_level", level=self.level + 1, all=len(self.levels)))

    def after_feedback(self):
        self.feedback = None
        if self.level + 1 < len(self.levels):
            self.level += 1
            self.start_level()
        else:
            self.end(True)

    def play_world(self, world):
        draw_panel(world, (6, 24, 252, 220))
        draw_panel(world, (264, 24, 210, 220))
        self.scene(world)

    def play_screen(self, screen):
        self.editor.draw(self, screen, self.EDITOR, 8, active=not self.messages)
        name = "main.py" if "module" not in self.spec else f"test_{self.spec['module']}.py"
        self.text(screen, name, 7.5, settings.DIM, topleft=(14, 29))
        level = self.t("machine_level", level=self.level + 1, all=len(self.levels))
        self.strip(screen, level, 13, 8, settings.ACCENT, x=430)
        self.rich(screen, self.note or self.pick(self.spec["task"]), (272, 31, 196, 92), 7.5, settings.TEXT)


class MachineState(EditorGame):
    name, help = "machine", "help_machine"
    PACE = 0.55  # seconds per item

    def start_code(self):
        self.clock, self.shown = 0.0, 0
        self.launch(
            "machine.py",
            {"code": self.editor.text, "items": self.spec["items"], "result": self.spec.get("result", "")},
        )

    def play_update(self, dt):
        if not self.messages or self.feedback:
            return
        ended = not self.messages.running
        self.events += self.messages.poll()
        self.clock += dt
        if self.shown < len(self.events) and self.clock > self.PACE:
            self.clock = 0.0
            self.judge(self.events[self.shown])
        elif ended and self.shown >= len(self.events) and self.messages:
            self.note = self.trouble() or self.note
            self.stop()
            self.sound("wrong")

    def stop(self):
        if self.messages:
            self.messages.process.stop()
        self.messages = None

    def judge(self, event) -> None:
        self.shown += 1
        if self.spec["kind"] == "lock":
            wanted = [str(n) for n in self.spec["wanted"]]
            if event["value"] == wanted:
                self.sound("unlock")
                self.stop()
                self.level_done()
            else:
                self.note = self.t(
                    "machine_output_wrong", got=" ".join(event["value"][:12]) or "-", want=" ".join(wanted)
                )
                self.sound("wrong")
                self.stop()
            return
        item, wanted = self.spec["items"][event["item"]], self.spec["wanted"][event["item"]]
        if event["value"] != wanted:
            text = ", ".join(f"{k} = {v!r}" for k, v in item.items())
            self.note = self.t(
                "machine_item_wrong", item=f"`{text}`", got=f"`{event['value']!r}`", want=f"`{wanted!r}`"
            )
            self.sound("wrong")
            self.hurt()
            self.stop()
            return
        self.sound("place")
        if self.shown == len(self.spec["items"]):
            self.stop()
            self.level_done()

    def scene(self, world):
        art = self.app.art
        if self.spec["kind"] == "lock":
            pygame.draw.circle(world, (110, 116, 140), (369, 186), 44)
            pygame.draw.circle(world, (60, 62, 84), (369, 186), 38)
            angle = self.time * 2 if self.messages else 0
            for i in range(8):
                a = angle + i * math.pi / 4
                pygame.draw.line(
                    world,
                    settings.ACCENT,
                    (369 + math.cos(a) * 26, 186 + math.sin(a) * 26),
                    (369 + math.cos(a) * 35, 186 + math.sin(a) * 35),
                    2,
                )
            pygame.draw.circle(world, settings.GOOD if self.solved else settings.PANEL_EDGE, (369, 186), 14)
            return
        for i in range(12):
            world.blit(art.tile("factory", 49 if i == 0 else 51 if i == 11 else 50), (272 + i * 16, 170))
        bins = self.spec["bins"]
        for i, _ in enumerate(bins):
            draw_panel(world, (280 + i * 64, 210, 48, 22), settings.PANEL_DARK, BIN_COLORS[i])
        if self.messages and self.shown < len(self.spec["items"]):
            share = min(1.0, self.clock / self.PACE)
            self.draw_item(world, self.spec["items"][self.shown], 276 + share * 80, 156)
        if self.messages and self.shown:
            last = self.shown - 1
            goal = bins.index(self.spec["wanted"][last])
            share = min(1.0, self.clock / self.PACE)
            self.draw_item(
                world, self.spec["items"][last], 356 + (304 + goal * 64 - 364) * share, 156 + 46 * share
            )

    def draw_item(self, world, item: dict, x: float, y: float) -> None:
        tile = {"red": 126, "blue": 86, "grey": 96}.get(item.get("colour"), 73)
        world.blit(self.app.art.tile("factory", tile), (x, y))

    def play_screen(self, screen):
        super().play_screen(screen)
        if self.spec["kind"] == "belt":
            for i, name in enumerate(self.spec["bins"]):
                self.text(screen, str(name), 8, BIN_COLORS[i], center=(304 + i * 64, 221))
            if self.messages and self.shown < len(self.spec["items"]):
                item = self.spec["items"][self.shown]
                self.text(
                    screen,
                    "  ".join(f"{k}={v!r}" for k, v in item.items()),
                    7.5,
                    settings.INFO,
                    center=(369, 146),
                )


class TrapState(EditorGame):
    name, help = "trap", "help_trap"

    def start_code(self):
        versions = [self.spec["right"], *[copy["code"] for copy in self.spec["copies"]]]
        self.launch(
            "trap.py", {"tests": self.editor.text, "module": self.spec["module"], "versions": versions}
        )

    def play_update(self, dt):
        if not self.messages or self.feedback:
            return
        ended = not self.messages.running
        self.events += self.messages.poll()
        if ended:
            self.judge()

    def judge(self) -> None:
        trouble, events = self.trouble(), self.events
        self.messages.process.stop()
        self.messages = None
        missed = [c for c, e in zip(self.spec["copies"], events[1:], strict=False) if e["failure"] is None]
        if len(events) < len(self.spec["copies"]) + 1:
            self.note = trouble
        elif not events[0]["tests"]:
            self.note = self.t("trap_none")
        elif events[0]["failure"]:
            self.note = self.t("trap_rejected", why=f"`{events[0]['failure']}`")
        elif missed:
            self.note = "\n".join(
                f"- {self.t('trap_missed', hint=self.pick(copy['hint']))}" for copy in missed
            )
        else:
            self.level_done()
            return
        self.sound("wrong")

    def scene(self, world):
        for number in range(len(self.spec["copies"]) + 1):
            x, y = 276 + number % 5 * 38, 142 + number // 5 * 50
            event = self.events[number] if number < len(self.events) else None
            caught = event is not None and event["failure"] is not None
            good = event is not None and caught != (number == 0)
            pygame.draw.rect(world, (20, 16, 28) if caught else (140, 100, 70), (x - 2, y + 26, 28, 5))
            image = self.app.art.character("RobotGrey" if number else "RobotGreen", "down", self.time * 4)
            world.blit(image, (x + 4, y + (22 if caught else 10)))
            if event:
                pygame.draw.circle(world, settings.GOOD if good else settings.BAD, (x + 12, y + 2), 4)

    def play_screen(self, screen):
        super().play_screen(screen)
        for number in range(len(self.spec["copies"]) + 1):
            x, y = 288 + number % 5 * 38, 180 + number // 5 * 50
            self.text(screen, "✓" if number == 0 else str(number), 7.5, settings.DIM, center=(x, y))


GAMES = {
    game.name: game
    for game in (
        SorterState,
        WeightState,
        TraceState,
        PathState,
        StackState,
        SliceState,
        ScopeState,
        ErrorsState,
        FlowState,
        LinesState,
        MachineState,
        TrapState,
    )
}
