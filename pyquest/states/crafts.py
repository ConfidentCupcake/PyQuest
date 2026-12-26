"""The screens of the games that exist in only one building, and of Memory. Rules: pyquest/games/crafts.py."""

import math
import sqlite3

import pygame

from pyquest import settings
from pyquest.games import crafts, git
from pyquest.states.base import WIDTH
from pyquest.states.game import GameState
from pyquest.states.play import BIN_COLORS, FLOOR, MachineState, TypedState
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_bar, draw_panel

LEFT, RIGHT = (pygame.K_LEFT, pygame.K_a), (pygame.K_RIGHT, pygame.K_d)
UP, DOWN = (pygame.K_UP, pygame.K_w), (pygame.K_DOWN, pygame.K_s)
PAINT = {
    "keyword": (255, 140, 170),
    "name": (226, 226, 238),
    "function": (120, 200, 255),
    "string": (158, 220, 140),
    "number": (255, 190, 110),
    "comment": (142, 140, 170),
}


class CraftState(GameState):
    """What these games share: a bar with the progress, and rounds that are mixed anew every time."""

    COUNT = 6  # tasks in one round

    def specs(self) -> list[dict]:
        return self.chapter.games[self.name]

    def choose(self, items: list, count: int) -> list:
        """Some of the tasks, mixed. The tutorial needs them in their order."""
        return items[:count] if self.coach else crafts.pick(items, count, self.seed)

    def draw_progress(self, world, share: float | None = None) -> None:
        share = self.round.index / len(self.round.tasks) if share is None else share
        draw_bar(world, (330, 10, 140, 6), share)

    def move(self, event, before, after) -> int:
        """-1, 1 or 0 for the keys that go one step back or on."""
        if self.pressed(event, *before):
            return -1
        return int(self.pressed(event, *after))

    def next_round(self) -> None:
        """For rules that are not a row of tasks: go on after the feedback."""
        self.feedback = None
        self.round.next()
        if self.round.over:
            self.end(self.round.won)


class MemoryState(CraftState):
    name, help = "memory", "help_memory"
    COLUMNS = 4

    def begin_round(self):
        pairs = [pair for spec in self.specs() for pair in spec["pairs"]]
        self.round, self.aim, self.wait = crafts.Memory(pairs, None if self.coach else self.seed), 0, 0.0

    def score(self):
        return self.round.right, len(self.round.pairs)

    def rules_text(self):
        return "\n".join(f"- {self.t(f'memory_rule_{n}', count=crafts.Memory.MOST)}" for n in (1, 2, 3))

    def review(self):
        lost = [pair for n, pair in enumerate(self.round.pairs) if n not in self.round.found]
        return [f"`{code}` = `{value}`" for code, value in lost]

    def card(self, place: int) -> pygame.Rect:
        return pygame.Rect(12 + place % self.COLUMNS * 115, 36 + place // self.COLUMNS * 66, 111, 58)

    def play_handle(self, event):
        count = len(self.round.cards)
        step = self.move(event, LEFT, RIGHT) + self.COLUMNS * self.move(event, UP, DOWN)
        if step:
            self.aim = (self.aim + step) % count
            self.sound("move")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = self.app.view.to_world(event.pos)
            for place in range(count):
                if self.card(place).collidepoint(point):
                    self.aim = place
                    self.turn()
        elif self.is_enter(event) or self.pressed(event, pygame.K_SPACE):
            self.turn()

    def turn(self) -> None:
        if self.wait:
            self.cover()
        if self.phase != "play" or self.round.visible(self.aim):
            return
        match = self.round.turn(self.aim)
        self.sound({None: "switch", True: "coin", False: "wrong"}[match])
        if match:
            self.burst(*self.card(self.aim).center)
        self.wait = 1.6 if match is False else 0.0
        if self.round.won:
            self.end(True)

    def cover(self) -> None:
        """Turn the two wrong cards back. After too many of them the round is lost."""
        self.wait = 0.0
        self.round.hide()
        if self.round.over:
            self.end(False)

    def play_update(self, dt):
        if self.wait:
            self.wait = max(0.0, self.wait - dt)
            if not self.wait:
                self.cover()

    def play_world(self, world):
        for place, (pair, side, _) in enumerate(self.round.cards):
            rect, chosen = self.card(place), place == self.aim
            shown = self.round.visible(place)
            fill = settings.PANEL_DARK if shown else (74, 60, 120)
            edge = settings.ACCENT if chosen else settings.GOOD if pair in self.round.found else None
            draw_panel(world, rect, fill, edge or settings.PANEL_EDGE)
            if not shown:
                icon = self.app.art.icon("Dice6" if (place * 7 + side) % 2 else "Scroll")
                world.blit(icon, icon.get_rect(center=rect.center))
        self.draw_progress(world, self.round.right / len(self.round.pairs))

    def play_screen(self, screen):
        for place, (_, _side, text) in enumerate(self.round.cards):
            if self.round.visible(place):
                rect = self.card(place)
                size = self.code_size(text, rect.w - 10, 40, 9)
                x = rect.centerx - len(text) * self.char_width(size) / 2
                self.code(screen, text, (x, rect.centery - size * 0.65), size)
        left = self.t("memory_left", count=crafts.Memory.MOST - self.round.misses)
        self.strip(screen, left, 13, 8, settings.ACCENT, x=100)


class LabelsState(CraftState):
    """School: which names can a variable have?"""

    name, help = "labels", "help_labels"

    def begin_round(self):
        self.round = crafts.Labels(
            [n for spec in self.specs() for n in spec["names"]], None if self.coach else self.seed
        )

    def review(self):
        return [f"`{n}`: {self.reason(n)}" for n in self.round.missed]

    def reason(self, name: str) -> str:
        return self.t(f"label_{crafts.name_problem(name) or 'fine'}")

    def play_handle(self, event):
        side = self.move(event, LEFT, RIGHT)
        if side:
            name = self.round.task
            self.side = side
            self.respond(self.round.answer(side > 0), f"`{name}`: {self.reason(name)}")

    def play_world(self, world):
        for x, color, icon in ((90, settings.BAD, "Skull"), (390, settings.GOOD, "")):
            draw_panel(world, (x - 60, FLOOR - 62, 120, 62), settings.PANEL, color)
            picture = self.app.art.monster(icon, self.time * 4) if icon else self.app.art.icon("Book")
            world.blit(pygame.transform.scale_by(picture, 2), (x - 16, FLOOR - 104))
        swing = math.sin(self.time * 2) * 3
        width = len(self.round.task) * 9 + 40
        shift = self.side * 90 if self.feedback else 0
        tag = pygame.Rect(0, 0, width, 40)
        tag.center = (WIDTH / 2 + shift, 84 + swing)
        pygame.draw.line(world, settings.DIM, (tag.centerx, 24), (tag.centerx, tag.top + 6), 2)
        draw_panel(world, tag, (236, 214, 170), (120, 84, 60))
        pygame.draw.circle(world, (120, 84, 60), (tag.centerx, tag.top + 6), 3)
        self.draw_progress(world)

    def play_screen(self, screen):
        shift, swing = (self.side * 90 if self.feedback else 0), math.sin(self.time * 2) * 3
        place = (WIDTH / 2 + shift, 88 + swing)
        self.text(screen, self.round.task, 14, (60, 36, 40), center=place)
        for x, key in ((90, "label_no"), (390, "label_yes")):
            self.text(screen, self.t(key), 9, center=(x, FLOOR - 30))


class LampState(CraftState):
    """Workshop: switches and a condition."""

    name, help = "lamp", "help_lamp"

    def begin_round(self):
        every = [c for spec in self.specs() for c in spec["conditions"]]
        self.round = crafts.Lamp(self.choose(every, self.COUNT))
        self.next_task()

    def next_task(self):
        self.aim, self.up = 0, set()

    @property
    def switches(self) -> list[str]:
        return crafts.Lamp.names(self.round.task)

    def review(self):
        return [f"`{c}`: {self.names(crafts.Lamp.fewest(c))}" for c in self.round.missed]

    def names(self, up: set) -> str:
        return ", ".join(f"`{name}`" for name in sorted(up)) or self.t("lamp_none")

    def play_handle(self, event):
        step = self.move(event, LEFT, RIGHT)
        if step:
            self.aim = (self.aim + step) % len(self.switches)
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE, *UP, *DOWN):
            self.up ^= {self.switches[self.aim]}
            self.sound("switch")
        elif self.is_enter(event):
            task, best = self.round.task, crafts.Lamp.fewest(self.round.task)
            lit = crafts.Lamp.lit(task, self.up)
            values = ", ".join(f"{name} = {name in best}" for name in self.switches)
            text = self.t("lamp_best", names=self.names(best), values=f"`{values}`")
            if lit and len(self.up) > len(best):
                text = f"{self.t('lamp_too_many')} {text}"
            self.respond(self.round.answer(set(self.up)), text)

    def play_world(self, world):
        lit = self.feedback and crafts.Lamp.lit(self.round.task, self.up)
        if lit:
            glow = pygame.Surface((160, 90), pygame.SRCALPHA)
            for size in (80, 60, 42):
                pygame.draw.circle(glow, (255, 226, 120, 40), (80, 30), size)
            world.blit(glow, (WIDTH / 2 - 80, 62))
        pygame.draw.circle(world, (255, 236, 150) if lit else (70, 66, 92), (WIDTH // 2, 92), 15)
        pygame.draw.circle(world, (40, 34, 50), (WIDTH // 2, 92), 15, 1)
        pygame.draw.rect(world, (150, 150, 170), (WIDTH // 2 - 7, 105, 14, 9))
        draw_panel(world, (70, 28, 340, 34))
        count = len(self.switches)
        for number, name in enumerate(self.switches):
            rect = self.switch(number, count)
            draw_panel(world, rect, settings.PANEL, settings.ACCENT if number == self.aim else settings.DIM)
            up = name in self.up
            slot = pygame.Rect(rect.centerx - 5, rect.y + 6, 10, 28)
            pygame.draw.rect(world, settings.PANEL_DARK, slot, border_radius=4)
            knob = (slot.x - 2, slot.y if up else slot.bottom - 12, 14, 12)
            pygame.draw.rect(world, settings.GOOD if up else settings.BAD, knob, border_radius=3)
        self.draw_progress(world)

    @staticmethod
    def switch(number: int, count: int) -> pygame.Rect:
        return pygame.Rect(WIDTH / 2 - count * 46 + number * 92 + 4, 126, 84, 52)

    def play_screen(self, screen):
        code = f"lamp = {self.round.task}"
        size = self.code_size(code, 320, 30, 11)
        x = WIDTH / 2 - len(code) * self.char_width(size) / 2
        self.code(screen, code, (x, 45 - size * 0.65), size)
        for number, name in enumerate(self.switches):
            rect = self.switch(number, len(self.switches))
            text = f"{name}: {name in self.up}"
            self.text(screen, text, 7, center=(rect.centerx, rect.bottom - 9))
        if not self.feedback:
            self.strip(screen, self.t("lamp_ask"), 200, 8.5, settings.INFO)


class DialState(CraftState, TypedState):
    """Bank: which range makes these numbers?"""

    name, COUNT = "dial", 7

    def begin_round(self):
        every = [text for spec in self.chapter.games["dial"] for text in spec["ranges"]]
        self.round = crafts.Dial(self.choose(every, self.COUNT))
        self.next_task()

    def review(self):
        return [f"`{crafts.Dial.numbers(m)}`: `{m}`" for m in self.round.missed]

    def explain(self, task):
        made = crafts.Dial.numbers(self.entry.text)
        yours = self.t("dial_yours", numbers=f"`{made}`") if made is not None else self.t("dial_no_range")
        text = self.t("answer_was", answer=f"`{task}`")
        return text if made == crafts.Dial.numbers(task) else f"{text}\n{yours[:160]}"

    def play_world(self, world):
        super().play_world(world)
        center, turn = (WIDTH // 2, 128), self.time * 0.4
        pygame.draw.circle(world, (92, 98, 122), center, 62)
        pygame.draw.circle(world, (60, 62, 84), center, 54)
        pygame.draw.circle(world, (110, 116, 140), center, 20)
        for number in range(24):
            angle = turn + number * math.pi / 12
            inner = 44 if number % 2 else 40
            points = [(center[0] + math.cos(angle) * d, center[1] + math.sin(angle) * d) for d in (inner, 51)]
            pygame.draw.line(world, settings.ACCENT if number == 0 else settings.DIM, *points)
        draw_panel(world, (30, 112, 420, 32), settings.PANEL_DARK)

    def play_screen(self, screen):
        super().play_screen(screen)
        numbers = "  ".join(map(str, crafts.Dial.numbers(self.round.task)))
        size = min(13, 400 / max(1, len(numbers)) / 0.62)
        self.text(screen, numbers, size, settings.ACCENT, center=(WIDTH / 2, 128))
        if not self.feedback:
            self.strip(screen, self.t("dial_ask"), 214, 9, settings.INFO)


class WheelState(CraftState):
    """Games with wheels: Up and Down turn one, Left and Right go to the next."""

    help = "help_wheels"
    rules_class = crafts.Wheels

    def begin_round(self):
        self.round = self.rules_class(self.choose(self.tasks(), self.COUNT))
        self.next_task()

    def tasks(self) -> list[dict]:
        """Every task has wheels, the words of the right answer, and what its scene needs."""
        return [
            {**spec, **task, "answer": [w[n] for w, n in zip(spec["wheels"], task["right"], strict=True)]}
            for spec in self.specs()
            for task in spec["tasks"]
        ]

    def next_task(self):
        self.wheel, self.turned = 0, [(self.seed + n) % len(w) for n, w in enumerate(self.wheels)]
        if self.coach:
            self.turned = [0] * len(self.wheels)

    @property
    def wheels(self) -> list[list[str]]:
        return self.round.task["wheels"]

    @property
    def words(self) -> list[str]:
        return [wheel[n] for wheel, n in zip(self.wheels, self.turned, strict=True)]

    def play_handle(self, event):
        across, down = self.move(event, LEFT, RIGHT), self.move(event, UP, DOWN)
        if across:
            self.wheel = (self.wheel + across) % len(self.wheels)
            self.sound("move")
        elif down:
            count = len(self.wheels[self.wheel])
            self.turned[self.wheel] = (self.turned[self.wheel] + down) % count
            self.sound("switch")
        elif self.is_enter(event):
            task = self.round.task
            self.respond(self.round.answer(self.words), self.explain(task, self.words))

    def explain(self, task, words) -> str:
        return self.t("answer_was", answer=f"`{'  '.join(task['answer'])}`")

    def place(self, number: int) -> pygame.Rect:
        count = len(self.wheels)
        width = min(200, 440 // count)
        return pygame.Rect(WIDTH / 2 - count * width / 2 + number * width + 4, 112, width - 8, 58)

    def play_world(self, world):
        draw_panel(world, (30, 28, 420, 76))
        for number in range(len(self.wheels)):
            rect = self.place(number)
            edge = settings.ACCENT if number == self.wheel else settings.PANEL_EDGE
            draw_panel(world, rect, settings.PANEL_DARK, edge)
            pygame.draw.rect(world, settings.PANEL, (rect.x + 3, rect.centery - 9, rect.w - 6, 18))
        self.draw_progress(world)

    def play_screen(self, screen):
        for number, wheel in enumerate(self.wheels):
            rect, chosen = self.place(number), self.turned[number]
            for step in (-1, 0, 1):
                if step and len(wheel) < 3:
                    continue
                word = wheel[(chosen + step) % len(wheel)]
                size = min(9 if step == 0 else 7.5, (rect.w - 8) / len(word) / 0.61)
                color = settings.TEXT if step == 0 else (92, 86, 122)
                self.text(screen, word, size, color, center=(rect.centerx, rect.centery + step * 18))


class DisguiseState(WheelState):
    """Spy tower: two methods in a row change a text."""

    name, rules_class = "disguise", crafts.Disguise

    def explain(self, task, words):
        lines = [super().explain(task, words)]
        if not self.feedback and self.round.missed and self.round.missed[-1] is task:
            lines.append(f"`{task['text']!r}{''.join(words)}` → `{self.round.result(task, words)}`")
        return "\n".join(lines)

    def review(self):
        return [
            f"`{m['text']!r}{''.join(m['answer'])}` → `{self.round.wanted(m)}`" for m in self.round.missed
        ]

    def play_world(self, world):
        super().play_world(world)
        image = pygame.transform.scale_by(self.app.art.character("Inspector", "down", self.time * 3), 2)
        world.blit(image, (222, 40))

    def play_screen(self, screen):
        super().play_screen(screen)
        task = self.round.task
        self.text(screen, self.t("before"), 8, settings.ACCENT, center=(126, 44))
        self.text(screen, self.t("after"), 8, settings.ACCENT, center=(354, 44))
        self.text(screen, repr(task["text"]), 9, center=(126, 66))
        self.text(screen, self.round.wanted(task), 9, settings.GOOD, center=(354, 66))
        self.text(screen, "text" + "".join(self.words), 7.5, settings.DIM, center=(WIDTH / 2, 92))


class PipeState(WheelState):
    """Factory: the two halves of a comprehension."""

    name, rules_class = "pipe", crafts.Pipe

    def explain(self, task, words):
        text = self.t("answer_was", answer=f"`{crafts.Pipe.code(task, task['answer'])}`")
        if self.round.result(task, words) != self.round.wanted(task):
            text += f"\n{self.t('pipe_yours', got=f'`{self.round.result(task, words)}`')}"
        return text

    def review(self):
        return [f"`{crafts.Pipe.code(m, m['answer'])}`" for m in self.round.missed]

    def play_world(self, world):
        super().play_world(world)
        for number in range(26):
            tile = 49 if number == 0 else 51 if number == 25 else 50
            world.blit(self.app.art.tile("factory", tile), (32 + number * 16, 82))
        shift = self.time * 14 % 48
        for number in range(8):
            world.blit(self.app.art.tile("factory", 73), (40 + number * 48 + shift, 68))

    def play_screen(self, screen):
        super().play_screen(screen)
        task = self.round.task
        self.text(screen, f"{task['data']}", 8.5, midleft=(42, 42))
        self.text(screen, f"→ {self.round.wanted(task)}", 8.5, settings.GOOD, midleft=(42, 56))
        code = crafts.Pipe.code(task, self.words)
        if not self.feedback:
            self.strip(screen, code, 183, 8.5, settings.TEXT)


class RelayState(WheelState):
    """Telegraph office: method, address and status."""

    name, rules_class = "relay", crafts.Relay

    def explain(self, task, words):
        return f"{super().explain(task, words)}\n{self.pick(task['why'])}"

    def review(self):
        return [f"{self.pick(m['ask'])} `{'  '.join(m['answer'])}`" for m in self.round.missed][:4]

    def play_world(self, world):
        super().play_world(world)
        for x, name in ((46, "Villager2"), (402, "RobotGreen")):
            world.blit(pygame.transform.scale_by(self.app.art.character(name, "down"), 2), (x, 184))
        pygame.draw.line(world, settings.DIM, (80, 200), (402, 200), 2)
        share = self.time * 0.5 % 1
        world.blit(self.app.art.icon("Letter"), (80 + share * 306, 192))

    def play_screen(self, screen):
        super().play_screen(screen)
        self.rich(screen, self.pick(self.round.task["ask"]), (42, 38, 396, 60), 9)


class ChoiceState(CraftState):
    """A program on the left and answers on the right."""

    help = "help_scope"

    def next_task(self):
        self.choice = 0

    def tasks(self) -> list[dict]:
        raise NotImplementedError

    def begin_round(self):
        self.round = crafts.Choice(self.choose(self.tasks(), self.COUNT))
        self.next_task()

    def option(self, row: int) -> pygame.Rect:
        return pygame.Rect(286, 64 + row * 21, 184, 18)

    def play_handle(self, event):
        options = self.round.task["options"]
        step = self.move(event, UP, DOWN)
        if step:
            self.choice = (self.choice + step) % len(options)
            self.sound("move")
        elif self.is_enter(event):
            self.answer(options[self.choice])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for row, option in enumerate(options):
                if self.option(row).collidepoint(self.app.view.to_world(event.pos)):
                    self.choice = row
                    self.answer(option)
                    break

    def answer(self, option: str) -> None:
        task = self.round.task
        self.respond(self.round.answer(option), self.explain(task))

    def play_world(self, world):
        draw_panel(world, (10, 26, 268, 216))
        draw_panel(world, (282, 26, 190, 34))
        for row in range(len(self.round.task["options"])):
            edge = settings.ACCENT if row == self.choice else settings.PANEL_EDGE
            draw_panel(world, self.option(row), settings.PANEL, edge)
        self.draw_progress(world)

    def play_screen(self, screen):
        task = self.round.task
        self.code(screen, task["code"], (20, 33), self.code_size(task["code"], 250, 202, 8.5))
        for row, option in enumerate(task["options"]):
            rect = self.option(row)
            color = settings.TEXT if row == self.choice else settings.DIM
            size = min(8, (rect.w - 12) / len(option) / 0.61)
            self.text(screen, option, size, color, midleft=(rect.x + 7, rect.centery))


class FamilyState(ChoiceState):
    """Café: from which class does a method come?"""

    name, COUNT = "family", 8

    def tasks(self):
        return [task for spec in self.specs() for task in crafts.family_tasks(spec)]

    def explain(self, task):
        way = " → ".join(f"`{name}`" for name in task["way"])
        if task["answer"] == "AttributeError":
            return self.t("family_none", way=way)
        return self.t("family_way", way=way, answer=f"`{task['answer']}`")

    def review(self):
        return [f"`{m['ask']}`: `{m['answer']}`" for m in self.round.missed]

    def play_screen(self, screen):
        super().play_screen(screen)
        self.text(screen, self.t("family_ask"), 8, settings.INFO, midleft=(290, 35))
        self.text(screen, self.round.task["ask"], 10, settings.ACCENT, midleft=(290, 50))


class RepairState(ChoiceState):
    """Toy shop: which special method is missing?"""

    name, COUNT = "repair", 8

    def tasks(self):
        return [crafts.repair_task(task) for spec in self.specs() for task in spec["toys"]]

    def explain(self, task):
        return f"{self.t('answer_was', answer=f'`{task["answer"]}`')}\n{self.pick(task['why'])}"

    def review(self):
        return [f"`{m['answer']}` {self.pick(m['why'])}" for m in self.round.missed][:4]

    def play_world(self, world):
        super().play_world(world)
        broken = not (self.feedback and self.feedback[0])
        step = 0 if broken else self.time * 8
        toy = pygame.transform.scale_by(self.app.art.character("RobotGrey", "down", step), 3)
        world.blit(pygame.transform.rotate(toy, 90) if broken else toy, (352, 168))

    def play_screen(self, screen):
        task = self.round.task
        shown = {**task, "code": task["code"].replace("@@", "    ???")}
        self.round.tasks[self.round.index] = shown
        super().play_screen(screen)
        self.round.tasks[self.round.index] = task
        self.text(screen, self.t("repair_ask"), 8, settings.INFO, midleft=(290, 35))
        self.text(screen, task["wanted"], 8, settings.ACCENT, midleft=(290, 50))


class ShelfState(CraftState, TypedState):
    """Archive: type the way from a folder to a file."""

    name, COUNT = "shelf", 6

    def begin_round(self):
        tasks = [
            {"files": spec["files"], "at": at, "goal": goal}
            for spec in self.chapter.games["shelf"]
            for at, goal in spec["ways"]
        ]
        self.round = crafts.Shelf(self.choose(tasks, self.COUNT))
        self.next_task()

    def explain(self, task):
        return f"{self.t('answer_was', answer=f'`{crafts.Shelf.shortest(task)}`')} {self.t('shelf_up')}"

    def review(self):
        return [f"`{m['at']}` → `{m['goal']}`: `{crafts.Shelf.shortest(m)}`" for m in self.round.missed]

    def play_world(self, world):
        super().play_world(world)
        draw_panel(world, (90, 26, 300, 178))
        rows = crafts.Shelf.rows(self.round.task["files"])
        for number, (depth, name, path) in enumerate(rows):
            y = 32 + number * 13
            if path in (self.round.task["at"], self.round.task["goal"]):
                pygame.draw.rect(world, settings.PANEL_EDGE, (94, y, 292, 13), border_radius=2)
            x = 104 + depth * 18
            color = (255, 204, 92) if name.endswith("/") else (226, 226, 238)
            pygame.draw.rect(world, color, (x, y + 3, 9, 7), 0 if name.endswith("/") else 1, border_radius=1)

    def play_screen(self, screen):
        super().play_screen(screen)
        task = self.round.task
        for number, (depth, name, path) in enumerate(crafts.Shelf.rows(task["files"])):
            y = 38.5 + number * 13
            self.text(screen, name, 8, midleft=(118 + depth * 18, y))
            note = "shelf_here" if path == task["at"] else "shelf_goal" if path == task["goal"] else ""
            if note:
                self.text(screen, self.t(note), 7.5, settings.ACCENT, midright=(382, y))
        if not self.feedback:
            self.strip(screen, self.t("shelf_ask"), 214, 9, settings.INFO)


class TokensState(CraftState):
    """Printing press: cut a line into tokens before the belt ends."""

    name, help, COUNT = "tokens", "help_tokens", 7
    SECONDS = 30

    def begin_round(self):
        every = [line for spec in self.specs() for line in spec["code"]]
        self.round = crafts.Tokens(self.choose(every, self.COUNT))
        self.next_task()

    def next_task(self):
        self.aim, self.marks, self.way = 1, set(), 0.0

    @staticmethod
    def pieces(line: str, cuts) -> str:
        places = [0, *sorted(cuts), len(line)]
        return "  ".join(
            f"`{line[a:b].strip()}`" for a, b in zip(places, places[1:], strict=False) if line[a:b].strip()
        )

    def review(self):
        return [self.pieces(line, crafts.Tokens.cuts(line)) for line in self.round.missed][:5]

    def play_handle(self, event):
        line, step = self.round.task, self.move(event, LEFT, RIGHT)
        if step:
            self.aim = (self.aim - 1 + step) % (len(line) - 1) + 1
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE, *UP, *DOWN):
            self.marks ^= {self.aim}
            self.sound("place")
        elif self.is_enter(event):
            self.deliver()

    def deliver(self) -> None:
        line = self.round.task
        # A cut before or after a space makes the same pieces.
        cuts = {len(line) - len(line[mark:].lstrip()) for mark in self.marks}
        text = self.t("tokens_are", tokens=self.pieces(line, crafts.Tokens.cuts(line)))
        self.respond(self.round.answer(cuts), text)

    def play_update(self, dt):
        if not (self.calm or self.coach or self.feedback):
            self.way += dt / self.SECONDS
            if self.way >= 1:
                self.way = 1.0
                self.deliver()

    @property
    def cell(self) -> float:
        return min(17, 400 / len(self.round.task))

    @property
    def left(self) -> float:
        return WIDTH / 2 - self.cell * len(self.round.task) / 2

    def play_world(self, world):
        for number in range(30):
            world.blit(self.app.art.tile("factory", 50), (number * 16, 132))
        draw_panel(world, (self.left - 6, 92, self.cell * len(self.round.task) + 12, 38), (236, 226, 200))
        shown = crafts.Tokens.cuts(self.round.task) if self.feedback else self.marks
        for mark in shown:
            x = self.left + mark * self.cell
            pygame.draw.line(world, settings.GOOD if self.feedback else settings.BAD, (x, 90), (x, 132), 2)
        x = self.left + self.aim * self.cell
        if not self.feedback:
            down = 4 if self.aim in self.marks else 0
            pygame.draw.polygon(world, (220, 220, 235), [(x - 6, 58), (x + 6, 58), (x, 84 + down)])
            pygame.draw.rect(world, (120, 84, 60), (x - 4, 42, 8, 16))
        draw_bar(world, (60, 160, 360, 7), 1 - self.way, settings.BAD if self.way > 0.7 else settings.INFO)
        self.draw_progress(world)

    def play_screen(self, screen):
        for column, char in enumerate(self.round.task):
            place = (self.left + (column + 0.5) * self.cell, 111)
            self.text(screen, char, min(14, self.cell / 0.75), (60, 36, 40), center=place)
        if not self.feedback:
            self.strip(screen, self.t("tokens_ask"), 190, 9, settings.INFO)


class TreeState(CraftState):
    """Clock tower: build the tree of an expression, from the numbers up to the root."""

    name, help, COUNT = "tree", "help_tree", 6

    def begin_round(self):
        every = [text for spec in self.specs() for text in spec["expressions"]]
        self.round, self.aim = crafts.Tree(self.choose(every, self.COUNT)), 0

    def score(self):
        return self.round.right, self.round.total

    def review(self):
        return [f"`{text}`" for text in self.round.missed]

    def play_handle(self, event):
        step, count = self.move(event, LEFT, RIGHT), len(self.round.nodes)
        if step:
            self.aim = (self.aim + step) % count
            self.sound("move")
        elif self.is_enter(event) or self.pressed(event, pygame.K_SPACE):
            built = self.round.build(self.aim)
            if built is None:
                return
            if not built:
                self.respond(False, self.t("tree_wrong"))
            elif self.round.complete:
                self.respond(True, self.t("tree_root", sign=f"`{self.sign(self.round.done[-1])}`"))
                self.aim = 0
            else:
                self.sound("place")

    def after_feedback(self):
        self.next_round()

    @staticmethod
    def sign(node) -> str:
        return {"Add": "+", "Sub": "-", "Mult": "*", "Div": "/", "FloorDiv": "//", "Mod": "%", "Pow": "**"}[
            type(node.op).__name__
        ]

    def places(self) -> dict:
        """The place of every number and operation: the order from left to right, and the height."""
        found, column = {}, 0

        def visit(node):
            nonlocal column
            left = getattr(node, "left", None)
            if left is not None:
                visit(left)
            number, column = column, column + 1
            if left is not None:
                visit(node.right)
            found[node] = number

        root = max(self.round.nodes, key=crafts.Tree.depth)
        visit(root)
        step = min(52, 420 / column)
        start = WIDTH / 2 - step * (column - 1) / 2
        return {
            node: (
                start + number * step,
                178 - (crafts.Tree.depth(node) if node in self.round.done else 0) * 24,
            )
            for node, number in found.items()
        }

    def play_world(self, world):
        draw_panel(world, (90, 26, 300, 26))
        draw_panel(world, (20, 58, 440, 140), settings.PANEL_DARK)
        places = self.places()
        for node in self.round.done:
            for side in (node.left, node.right):
                pygame.draw.line(world, (180, 140, 100), places[node], places[side], 3)
        for node, (x, y) in places.items():
            if node in self.round.nodes:
                chosen = self.round.nodes.index(node) == self.aim
                color = settings.GOOD if node in self.round.done else settings.PANEL
                pygame.draw.circle(world, color, (x, y), 11)
                pygame.draw.circle(world, settings.ACCENT if chosen else settings.PANEL_EDGE, (x, y), 11, 2)
            else:
                draw_panel(world, (x - 11, y - 9, 22, 18), settings.PANEL)
        self.draw_progress(world, self.round.right / self.round.total)

    def play_screen(self, screen):
        text = self.round.text
        self.code(screen, text, (WIDTH / 2 - len(text) * self.char_width(11) / 2, 32), 11)
        for node, place in self.places().items():
            shown = self.sign(node) if node in self.round.nodes else str(node.value)
            color = settings.PANEL_DARK if node in self.round.done else settings.TEXT
            self.text(screen, shown, 10, color, center=place)
        if not self.feedback:
            self.strip(screen, self.t("tree_ask"), 214, 8.5, settings.INFO)


class PaintState(CraftState):
    """Lighthouse: give every word its colour."""

    name, help = "paint", "help_paint"

    def begin_round(self):
        codes = self.choose([spec["code"] for spec in self.specs()], 2)
        self.round, self.color = crafts.Paint(codes), 0

    def play_handle(self, event):
        step, kinds = self.move(event, LEFT, RIGHT), crafts.KINDS
        if step:
            self.color = (self.color + step) % len(kinds)
            self.sound("move")
        elif event.type == pygame.KEYDOWN and pygame.K_1 <= event.key < pygame.K_1 + len(kinds):
            self.color = event.key - pygame.K_1
            self.paint()
        elif self.is_enter(event) or self.pressed(event, pygame.K_SPACE):
            self.paint()

    def paint(self) -> None:
        task = self.round.task
        if self.round.answer(crafts.KINDS[self.color]):
            self.sound("place")
            self.after_feedback()
        else:
            kind = task["kind"]
            text = f"`{task['word']}`: **{self.t(f'paint_{kind}')}**. {self.t(f'paint_{kind}_why')}"
            self.respond(False, text)

    def review(self):
        return [f"`{m['word']}`: {self.t(f'paint_{m["kind"]}')}" for m in self.round.missed]

    def play_world(self, world):
        draw_panel(world, (30, 28, 420, 144), settings.PANEL_DARK)
        for number, kind in enumerate(crafts.KINDS):
            rect = pygame.Rect(18 + number * 75, 200, 71, 28)
            chosen = number == self.color
            draw_panel(world, rect.move(0, -4 * chosen), settings.PANEL, PAINT[kind])
            pygame.draw.rect(world, PAINT[kind], (rect.x + 5, rect.y + 5 - 4 * chosen, rect.w - 10, 6))
        task = self.round.task
        x, y, size = self.place(task)
        width = len(task["word"]) * self.char_width(size)
        pygame.draw.rect(world, settings.ACCENT, (x - 2, y - 1, width + 4, size * 1.35), 1, border_radius=2)
        self.draw_progress(world)

    def place(self, word) -> tuple[float, float, float]:
        size = self.code_size(word["code"], 396, 128, 11)
        x = 42 + word["column"] * self.char_width(size)
        return x, 36 + word["row"] * size * 1.35, size

    def play_screen(self, screen):
        task = self.round.task
        x, y, size = self.place({**task, "row": 0, "column": 0})
        for row, line in enumerate(task["code"].split("\n")):
            self.text(screen, line, size, (120, 116, 150), topleft=(x, y + row * size * 1.35))
        for word in self.round.tasks[: self.round.index]:
            if word["code"] == task["code"]:
                x, y, size = self.place(word)
                self.text(screen, word["word"], size, PAINT[word["kind"]], topleft=(x, y))
        for number, kind in enumerate(crafts.KINDS):
            place = (53 + number * 75, 219 - 4 * (number == self.color))
            self.text(screen, f"{number + 1} {self.t(f'paint_{kind}')}", 7, PAINT[kind], center=place)


class WrapState(CraftState):
    """Guild hall: decorators in the right order."""

    name, help = "wrap", "help_wrap"

    def begin_round(self):
        tasks = [{**spec, "order": order} for spec in self.specs() for order in spec["orders"]]
        self.round = crafts.Wrap(self.choose(tasks, self.COUNT))
        self.next_task()

    def next_task(self):
        order = self.round.task["order"]
        self.row, self.order = 0, order[1:] + order[:1]

    def review(self):
        return [" ".join(f"`@{name}`" for name in m["order"]) for m in self.round.missed]

    def play_handle(self, event):
        step = self.move(event, UP, DOWN)
        if step:
            goal = (self.row + step) % len(self.order)
            if getattr(event, "mod", 0) & pygame.KMOD_SHIFT:
                self.order[self.row], self.order[goal] = self.order[goal], self.order[self.row]
                self.sound("place")
            else:
                self.sound("move")
            self.row = goal
        elif self.is_enter(event):
            task = self.round.task
            made = crafts.Wrap.output(task, self.order)
            text = self.t("answer_was", answer=" ".join(f"`@{name}`" for name in task["order"]))
            if made != crafts.Wrap.output(task, task["order"]):
                text += f"\n{self.t('pipe_yours', got=f'`{made}`')}"
            self.respond(self.round.answer(self.order[:]), f"{text}\n{self.t('wrap_why')}")

    def play_world(self, world):
        draw_panel(world, (10, 26, 240, 160))
        for row in range(len(self.order)):
            edge = settings.ACCENT if row == self.row else settings.PANEL_EDGE
            draw_panel(world, (262, 58 + row * 20, 144, 17), settings.PANEL, edge)
            pygame.draw.rect(world, BIN_COLORS[row % 4], (266, 62 + row * 20, 6, 9))
        draw_panel(world, (262, 58 + len(self.order) * 20, 206, 30), settings.PANEL_DARK)
        size = 34
        for row in range(len(self.order)):
            rect = pygame.Rect(0, 0, size, size)
            rect.inflate_ip((len(self.order) - row) * 8, (len(self.order) - row) * 8)
            rect.center = (440, 86)
            name = self.round.task["order"]
            color = BIN_COLORS[sorted(name).index(self.order[row]) % 4]
            pygame.draw.rect(world, color, rect, border_radius=3)
            pygame.draw.rect(world, (40, 34, 50), rect, 1, border_radius=3)
        self.draw_progress(world)

    def play_screen(self, screen):
        task = self.round.task
        self.code(screen, task["code"], (18, 33), self.code_size(task["code"], 226, 148, 8))
        self.text(screen, self.t("wanted"), 8, settings.ACCENT, midleft=(264, 34))
        self.text(screen, crafts.Wrap.output(task, task["order"])[:36], 9, settings.GOOD, midleft=(264, 47))
        for row, name in enumerate(self.order):
            self.text(screen, f"@{name}", 8, midleft=(278, 66.5 + row * 20))
        code, y = task["function"], 63 + len(self.order) * 20
        self.code(screen, code, (268, y), self.code_size(code, 194, 24, 8))
        if not self.feedback:
            self.strip(screen, self.t("wrap_ask"), 214, 8.5, settings.INFO)


class SortingState(CraftState):
    """Racetrack: swap cars as an algorithm would do it."""

    name, help = "sorting", "help_sorting"

    def begin_round(self):
        self.round = crafts.Sorting(self.choose(self.specs(), 2))
        self.aim, self.first = 0, None

    def score(self):
        return self.round.right, self.round.total

    def review(self):
        return [
            f"{self.t(f'sorting_{how}')} `{numbers}`: `{numbers[a]}` ↔ `{numbers[b]}`"
            for how, numbers, (a, b) in self.round.missed
        ]

    def play_handle(self, event):
        step = self.move(event, LEFT, RIGHT)
        if step:
            self.aim = (self.aim + step) % len(self.round.numbers)
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE) or self.is_enter(event):
            if self.first is None:
                self.first = self.aim
                self.sound("switch")
            elif self.first == self.aim:
                self.first = None
            else:
                self.swap(self.first, self.aim)
                self.first = None

    def swap(self, first: int, second: int) -> None:
        numbers, (a, b) = self.round.numbers[:], self.round.todo[0]
        right = self.round.swap(first, second)
        why = self.t(f"sorting_{self.round.how}_why")
        if not right:
            swap = self.t("sorting_next", first=f"`{numbers[a]}`", second=f"`{numbers[b]}`")
            self.respond(False, f"{swap}\n{why}")
        elif not self.round.todo:
            self.respond(True, self.t("sorting_done"))
        else:
            self.sound("place")

    def after_feedback(self):
        self.next_round()

    def car(self, place: int) -> float:
        return WIDTH / 2 + (place - (len(self.round.numbers) - 1) / 2) * 50

    def play_world(self, world):
        pygame.draw.rect(world, (70, 70, 84), (0, 104, WIDTH, 74))
        for x in range(0, WIDTH, 24):
            pygame.draw.rect(world, (230, 230, 240), (x, 174, 12, 3))
        draw_panel(world, (40, 28, 400, 44))
        for place, number in enumerate(self.round.numbers):
            x, height = self.car(place), 14 + number * 5
            picked = place in (self.aim, self.first)
            color = BIN_COLORS[number % 4]
            top = 168 - height - 6 * (place == self.first)
            pygame.draw.rect(world, color, (x - 13, top, 26, height), border_radius=4)
            pygame.draw.rect(world, (40, 34, 50), (x - 13, top, 26, height), 1, border_radius=4)
            for wheel in (-8, 8):
                pygame.draw.circle(world, (30, 26, 40), (x + wheel, top + height), 4)
            if picked:
                edge = settings.ACCENT if place == self.aim else settings.INFO
                pygame.draw.rect(world, edge, (x - 17, top - 4, 34, height + 10), 2, border_radius=4)
        self.draw_progress(world, self.round.right / self.round.total)

    def play_screen(self, screen):
        how = self.round.how
        self.text(screen, self.t(f"sorting_{how}"), 9, settings.ACCENT, center=(WIDTH / 2, 38))
        self.rich(screen, self.t(f"sorting_{how}_why"), (50, 47, 380, 24), 7.5)
        for place, number in enumerate(self.round.numbers):
            self.text(screen, str(number), 9, (40, 34, 50), center=(self.car(place), 157))
        if not self.feedback:
            self.strip(screen, self.t("sorting_ask"), 214, 8.5, settings.INFO)


class SignalState(CraftState):
    """Train station: which lines need the lock?"""

    name, help, COUNT = "signal", "help_signal", 5

    def begin_round(self):
        tasks = [task for spec in self.specs() for task in spec["tracks"]]
        self.round = crafts.Signal(self.choose(tasks, self.COUNT))
        self.next_task()

    def next_task(self):
        self.row, self.first = 1, None

    @property
    def marked(self) -> tuple[int, int]:
        return tuple(sorted((self.row, self.row if self.first is None else self.first)))

    def review(self):
        return [self.pick(m["why"]) for m in self.round.missed][:4]

    def play_handle(self, event):
        count, step = self.round.task["code"].count("\n") + 1, self.move(event, UP, DOWN)
        if step:
            self.row = (self.row - 1 + step) % count + 1
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE):
            self.first = self.row if self.first is None else None
            self.sound("switch")
        elif self.is_enter(event):
            task = self.round.task
            a, b = task["guard"]
            lines = str(a) if a == b else f"{a}-{b}"
            self.respond(
                self.round.answer(self.marked),
                f"{self.t('signal_lines', lines=lines)} {self.pick(task['why'])}",
            )

    def play_world(self, world):
        draw_panel(world, (10, 26, 280, 160))
        size, top = self.code_size(self.round.task["code"], 236, 146, 9), 34
        first, last = self.round.task["guard"] if self.feedback else self.marked
        bar = (16, top + (first - 1) * size * 1.35 - 1, 268, (last - first + 1) * size * 1.35 + 1)
        pygame.draw.rect(world, (52, 92, 72) if self.feedback else (92, 78, 60), bar, border_radius=2)
        # two lines that share one piece of track
        for y in (70, 150):
            pygame.draw.line(world, (150, 140, 130), (300, y), (340, 110), 3)
            pygame.draw.line(world, (150, 140, 130), (420, 110), (466, y), 3)
        pygame.draw.line(world, (150, 140, 130), (340, 110), (420, 110), 3)
        crash = bool(self.feedback) and not self.feedback[0]
        for number, y in enumerate((70, 150)):
            share = 0.5 if crash else (self.time * 0.25 + number * 0.5) % 1
            x = 300 + share * 166
            down = min(1, share * 166 / 40, (1 - share) * 166 / 46)
            spot = y + (110 - y) * down
            draw_panel(
                world, (x - 11, spot - 7 + crash * number * 6, 22, 13), BIN_COLORS[number], (40, 34, 50)
            )
        light = settings.BAD if self.first is None else settings.GOOD
        pygame.draw.rect(world, (50, 44, 62), (376, 72, 8, 26))
        pygame.draw.circle(world, light, (380, 76), 5)
        self.draw_progress(world)

    def play_screen(self, screen):
        code = self.round.task["code"]
        size = self.code_size(code, 236, 146, 9)
        self.code(screen, code, (40, 34), size)
        for row in range(code.count("\n") + 1):
            y = 34 + row * size * 1.35
            self.text(screen, str(row + 1), size * 0.85, settings.DIM, topright=(35, y))
        if not self.feedback:
            self.strip(screen, self.t("signal_ask"), 200, 8.5, settings.INFO)


class ConsoleState(CraftState):
    """Games with a console: a task, a place for pictures, and lines that are typed."""

    LINES = 9

    def next_task(self):
        self.entry, self.output = Entry(), []

    def play_handle(self, event):
        if self.is_enter(event):
            if self.entry.text.strip():
                self.run(self.entry.clear().strip())
        else:
            self.entry.handle(event)

    def run(self, line: str) -> None:
        raise NotImplementedError

    def tell(self, text: str, color=settings.TEXT) -> None:
        width = int(272 / self.char_width(7.5))
        for line in text.split("\n") if text else []:
            self.output += [(line[n : n + width], color) for n in range(0, max(1, len(line)), width)]
        self.output = self.output[-self.LINES :]

    def play_world(self, world):
        draw_panel(world, (8, 26, 464, 44))
        draw_panel(world, (8, 74, 292, 128), settings.PANEL_DARK)
        draw_panel(world, (8, 206, 464, 20), settings.PANEL_DARK, settings.ACCENT)
        draw_panel(world, (306, 74, 166, 128))
        self.draw_progress(world)

    def play_screen(self, screen):
        self.rich(screen, self.pick(self.round.task["ask"]), (18, 32, 444, 36), 8.5)
        for row, (line, color) in enumerate(self.output):
            self.text(screen, line, 7.5, color, topleft=(16, 80 + row * 13))
        if not self.feedback:
            self.entry.draw(self, screen, (16, 206, 448, 20), 9, prompt=self.prompt)


class GitGameState(ConsoleState):
    """Town hall: bring a project back with git commands."""

    name, help, COUNT, prompt = "git", "help_console", 5, "$ "

    def begin_round(self):
        tasks = [task for spec in self.specs() for task in spec["cases"]]
        self.round = git.TimeMachine(self.choose(tasks, self.COUNT))
        self.next_task()

    def review(self):
        return [f"`{'` , `'.join(m['solution'])}`" for m in self.round.missed]

    def run(self, line):
        task = self.round.task
        self.tell(f"$ {line}", settings.INFO)
        try:
            self.tell(self.round.run(line))
        except (git.GitError, KeyError, ValueError, IndexError) as error:
            self.tell(f"error: {error}", settings.BAD)
        if self.round.solved or self.round.left <= 0:
            way = " ".join(f"`{command}`" for command in task["solution"])
            text = f"{self.t('git_way', way=way)}\n{self.pick(task['why'])}"
            self.respond(self.round.answer(None), text)
        else:
            self.sound("ok")

    def play_world(self, world):
        super().play_world(world)
        for row, (name, _) in enumerate(self.round.repo.history()[:5]):
            x, y = 318, 92 + row * 14
            if row:
                pygame.draw.line(world, settings.DIM, (x, y - 14), (x, y), 2)
            color = settings.ACCENT if name == self.round.repo.head else settings.INFO
            pygame.draw.circle(world, color, (x, y), 4)

    def play_screen(self, screen):
        super().play_screen(screen)
        repo = self.round.repo
        self.text(screen, f"{self.t('git_branch')}: {repo.branch}", 7.5, settings.ACCENT, midleft=(312, 81))
        for row, (name, message) in enumerate(repo.history()[:5]):
            self.text(screen, f"{name} {message}"[:26], 7, midleft=(326, 92 + row * 14))
        for row, line in enumerate(repo.status()[1:4]):
            self.text(screen, line[:28], 7, settings.DIM, midleft=(312, 168 + row * 11))
        if not self.feedback:
            self.strip(screen, self.t("git_left", count=self.round.left), 13, 8, settings.ACCENT, x=180)


class DetectiveState(ConsoleState):
    """Warehouse: solve a case with queries."""

    name, help, COUNT, prompt = "detective", "help_console", 5, "sql> "

    def begin_round(self):
        specs = self.specs()
        spec = specs[self.seed % len(specs)]
        tasks = [{**task, "setup": spec["setup"], "tables": spec["tables"]} for task in spec["clues"]]
        self.round = crafts.Detective(tasks[: self.COUNT])  # a case is told in its order
        self.next_task()

    def next_task(self):
        super().next_task()
        self.entry = Entry(limit=200)

    def review(self):
        return [f"`{m['solution']}`" for m in self.round.missed][:4]

    def run(self, line):
        task = self.round.task
        self.tell(f"sql> {line}", settings.INFO)
        try:
            columns, rows = crafts.Detective.query(task["setup"], line)
        except (sqlite3.Error, sqlite3.Warning) as error:
            self.tell(str(error), settings.BAD)  # a typing mistake costs nothing
            self.sound("wrong")
            return
        self.tell(" | ".join(columns), settings.ACCENT)
        self.tell("\n".join(" | ".join(map(str, row)) for row in rows[:6]) or self.t("sql_no_rows"))
        right = self.round.check(task, line)
        if not right and line.lower().replace(" ", "").startswith("select*from"):
            self.sound("ok")  # looking at a whole table is free
            return
        way = self.t("answer_was", answer=f"`{task['solution']}`")
        story = self.pick(task["story"])
        self.respond(self.round.answer(line), story if right else f"{way}\n{story}")

    def play_world(self, world):
        super().play_world(world)
        image = pygame.transform.scale_by(self.app.art.character("Inspector", "left"), 2)
        world.blit(image, (434, 168))

    def play_screen(self, screen):
        super().play_screen(screen)
        self.text(screen, self.t("sql_tables"), 8, settings.ACCENT, midleft=(314, 82))
        for row, line in enumerate(self.round.task["tables"]):
            self.text(screen, line, 7, midleft=(314, 94 + row * 11))


class LabState(MachineState):
    """Shipyard: repair one step of the movement. The code runs for every picture of the test."""

    name, help, PACE = "lab", "help_machine", 0.4

    def scene(self, world):
        box = pygame.Rect(272, 140, 194, 92)
        pygame.draw.rect(world, (58, 110, 160), box, border_radius=3)
        for number in range(6):
            x = box.x + (number * 34 + self.time * 9) % box.w
            pygame.draw.line(
                world, (110, 160, 200), (x, box.y + 12 + number * 13), (x + 8, box.y + 12 + number * 13)
            )
        spots = self.spec["spots"]
        shown = min(self.shown, len(spots) - 1) if self.messages or self.solved else 0
        for rect in spots[shown].get("crates", []):
            pygame.draw.rect(world, (190, 130, 80), pygame.Rect(rect).move(box.topleft), border_radius=1)
            pygame.draw.rect(world, (110, 70, 50), pygame.Rect(rect).move(box.topleft), 1, border_radius=1)
        boat = pygame.Rect(spots[shown]["boat"]).move(box.topleft)
        pygame.draw.rect(world, (236, 226, 200), boat, border_radius=2)
        pygame.draw.rect(world, (90, 60, 60), boat, 1, border_radius=2)

    def play_screen(self, screen):
        super().play_screen(screen)
        if self.messages and self.shown < len(self.spec["items"]):
            item = self.spec["items"][self.shown]
            text = "  ".join(f"{k}={v!r}" for k, v in item.items())
            self.text(screen, text[:48], 7, settings.INFO, center=(369, 132))


CRAFTS = {
    game.name: game
    for game in (
        MemoryState,
        LabelsState,
        LampState,
        DialState,
        DisguiseState,
        FamilyState,
        ShelfState,
        PipeState,
        TokensState,
        TreeState,
        PaintState,
        WrapState,
        RepairState,
        SortingState,
        SignalState,
        GitGameState,
        DetectiveState,
        RelayState,
        LabState,
    )
}
