"""The screens of the four games on the island. Rules: pyquest/games/island.py."""

import random

import pygame

from pyquest import settings
from pyquest.games import island, judge
from pyquest.states.crafts import DOWN, LEFT, RIGHT, UP, ChoiceState, CraftState
from pyquest.states.play import MachineState
from pyquest.ui.panel import draw_panel

POOL = pygame.Rect(270, 130, 198, 108)
GREY, DARK, WHITE, INK = (222, 222, 226), (150, 150, 158), (250, 250, 252), (30, 30, 40)


class MazeState(MachineState):
    """The player's program finds the way through one maze after the other."""

    name, help, PACE = "maze", "help_machine", 0.5
    STEP = 0.05  # seconds for one step of the figure

    def start_level(self):
        super().start_level()
        self.shown, self.places, self.walked, self.problem = 0, [], 0.0, ""

    def start_code(self):
        self.places, self.walked = [], 0.0
        super().start_code()

    @property
    def maze(self) -> list[str]:
        items = self.spec["items"]
        return items[min(max(0, self.shown - bool(self.places)), len(items) - 1)]["maze"]

    def play_update(self, dt):
        if self.places and not self.feedback:  # the figure is walking
            self.walked += dt / min(self.STEP, self.PACE)
            if self.walked >= len(self.places) + 3:
                self.arrived()
            return
        super().play_update(dt)

    def judge(self, event):
        item = self.spec["items"][event["item"]]
        self.shown += 1
        self.places, self.problem = island.walk(item["maze"], event["value"])
        if not self.problem and self.spec.get("shortest"):
            if len(self.places) - 1 > island.shortest(item["maze"]):
                self.problem = "long"
        self.walked = 0.0

    def arrived(self) -> None:
        self.places = []
        if self.problem:
            self.note = self.t(f"maze_{self.problem}")
            self.sound("wrong")
            self.hurt()
            self.shown -= 1
            self.stop()
            return
        self.sound("place")
        self.clock = self.PACE
        if self.shown == len(self.spec["items"]):
            self.stop()
            self.level_done()

    def scene(self, world):
        maze = self.maze
        width, height = len(maze[0]), len(maze)
        size = min(POOL.w // width, POOL.h // height)
        left, top = POOL.centerx - size * width // 2, POOL.bottom - size * height
        pygame.draw.rect(world, (150, 190, 120), (left, top, size * width, size * height))
        for y, row in enumerate(maze):
            for x, letter in enumerate(row):
                box = pygame.Rect(left + x * size, top + y * size, size, size)
                if letter == "#":
                    pygame.draw.rect(world, (54, 104, 70), box)
                    pygame.draw.rect(world, (80, 140, 86), (box.x, box.y, size, max(1, size // 3)))
                elif letter == "G":
                    pygame.draw.rect(world, settings.ACCENT, box.inflate(-2, -2))
        steps = self.places or [island.find(maze, "S")]
        now = min(int(self.walked), len(steps) - 1)
        for x, y in steps[:now]:
            pygame.draw.rect(
                world, (226, 214, 160), (left + x * size + size // 3, top + y * size + size // 3, 3, 3)
            )
        x, y = steps[now]
        hero = self.app.art.character(self.app.hero, "down", self.time * 6 if self.places else 0)
        world.blit(hero, hero.get_rect(midbottom=(left + x * size + size // 2, top + (y + 1) * size + 1)))

    def play_screen(self, screen):
        super().play_screen(screen)
        if len(self.spec["items"]) > 1:
            number = min(self.shown + (not self.places), len(self.spec["items"]))
            text = self.t("maze_number", number=number, all=len(self.spec["items"]))
            self.text(screen, text, 6.5, settings.DIM, topright=(468, 30))


class WindowState(CraftState):
    """Glassworks: put the parts of a window into the grid until it looks like the model."""

    name, help, COUNT = "window", "help_window", 3
    MODEL, MINE = pygame.Rect(10, 28, 226, 160), pygame.Rect(244, 28, 226, 160)

    def begin_round(self):
        self.round = island.Rebuild(self.choose(self.specs(), self.COUNT))
        self.next_task()

    def next_task(self):
        self.chosen = 0

    def play_handle(self, event):
        count = len(self.round.at)
        moves = ((LEFT, 0, -1), (RIGHT, 0, 1), (UP, -1, 0), (DOWN, 1, 0))
        if self.pressed(event, pygame.K_TAB):
            back = getattr(event, "mod", 0) & pygame.KMOD_SHIFT
            self.chosen = (self.chosen + (-1 if back else 1)) % count
            self.sound("move")
        elif self.pressed(event, pygame.K_SPACE):
            self.sound("place" if self.round.change(self.chosen, wider=True) else "wrong")
        elif self.is_enter(event):
            task, right = self.round.task, self.round.answer(self.round.at)
            lines = [island.Rebuild.line(w, w["at"]) for w in task["widgets"]]
            wrong = [
                f"`{x}`"
                for x, w, at in zip(lines, task["widgets"], self.round.at, strict=True)
                if at != w["at"]
            ]
            self.respond(right, self.t("window_right") if right else "\n".join(wrong[:3]))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = self.app.view.to_world(event.pos)
            for number, at in enumerate(self.round.at):
                if self.cell(self.MINE, at).collidepoint(point):
                    self.chosen = number
                    self.sound("move")
        else:
            for keys, down, right in moves:
                if self.pressed(event, *keys):
                    self.sound("move" if self.round.change(self.chosen, down, right) else "wrong")

    def review(self):
        return [self.pick(task["title"]) for task in self.round.missed]

    @staticmethod
    def cell(window: pygame.Rect, at) -> pygame.Rect:
        row, column, span = at
        wide, high = (window.w - 14) // island.COLUMNS, (window.h - 24) // island.ROWS
        return pygame.Rect(window.x + 7 + column * wide, window.y + 18 + row * high, wide * span, high)

    def draw_window(self, world, window: pygame.Rect, places: list, chosen: int = -1) -> None:
        pygame.draw.rect(world, (60, 60, 76), window.inflate(2, 2), border_radius=3)
        pygame.draw.rect(world, GREY, window, border_radius=2)
        pygame.draw.rect(world, WHITE, (window.x, window.y, window.w, 13), border_radius=2)
        for number, color in enumerate(((120, 120, 130), (120, 120, 130), (220, 90, 90))):
            pygame.draw.rect(world, color, (window.right - 34 + number * 11, window.y + 4, 5, 5))
        if chosen >= 0:  # the grid only helps where you build
            for row in range(island.ROWS):
                for column in range(island.COLUMNS):
                    pygame.draw.rect(world, (204, 204, 212), self.cell(window, (row, column, 1)), 1)
        for number, (widget, at) in enumerate(zip(self.round.task["widgets"], places, strict=True)):
            box = self.cell(window, at).inflate(-4, -4)
            if widget["kind"] == "Button":
                pygame.draw.rect(world, WHITE, box, border_radius=2)
                pygame.draw.rect(world, DARK, box, 1, border_radius=2)
            elif widget["kind"] in ("Entry", "Text"):
                pygame.draw.rect(world, WHITE, box)
                pygame.draw.rect(world, DARK, box, 1)
                pygame.draw.line(world, INK, box.topleft, (box.right - 1, box.y))
            if number == chosen:
                pygame.draw.rect(world, (230, 120, 40), box.inflate(2, 2), 1)

    def play_world(self, world):
        widgets = self.round.task["widgets"]
        self.draw_window(world, self.MODEL, [w["at"] for w in widgets])
        self.draw_window(world, self.MINE, self.round.at, self.chosen)
        draw_panel(world, (10, 194, 460, 48), settings.PANEL_DARK)
        self.draw_progress(world)

    def play_screen(self, screen):
        task = self.round.task
        for window, places, key in (
            (self.MODEL, [w["at"] for w in task["widgets"]], "window_model"),
            (self.MINE, self.round.at, "window_mine"),
        ):
            title = f"{self.pick(task['title'])}  ({self.t(key)})"
            self.text(screen, title, 7, INK, midleft=(window.x + 5, window.y + 6))
            for widget, at in zip(task["widgets"], places, strict=True):
                box = self.cell(window, at)
                size = min(7.5, (box.w - 8) / max(1, len(widget["text"])) / 0.61)
                self.text(screen, widget["text"], size, INK, center=box.center)
        if not self.feedback:
            widget = task["widgets"][self.chosen]
            more = "" if widget["kind"] in ("Entry", "Text") else f', text="{widget["text"]}"'
            code = f"{widget['name']} = tk.{widget['kind']}(window{more})\n"
            self.code(screen, code + island.Rebuild.line(widget, self.round.at[self.chosen]), (20, 200), 8.5)


class RoutesState(ChoiceState):
    """Radio house: which function answers this address?"""

    name, COUNT = "routes", 8

    def tasks(self):
        return [task for spec in self.specs() for task in island.route_tasks(spec)]

    def explain(self, task):
        name = task["answer"]
        text = self.t(f"routes_{name}") if name in ("404", "405") else self.t("routes_way", name=f"`{name}`")
        return f"`{task['ask']}`: {text}"

    def review(self):
        return [f"`{m['ask']}`: `{m['answer']}`" for m in self.round.missed]

    def play_screen(self, screen):
        super().play_screen(screen)
        self.text(screen, self.t("routes_ask"), 8, settings.INFO, midleft=(290, 35))
        self.text(screen, self.round.task["ask"], 9, settings.ACCENT, midleft=(290, 50))


class TidyState(CraftState):
    """Mira's house: a messy program becomes readable, step by step, and the test must stay green."""

    name, help, CODE = "tidy", "help_scope", pygame.Rect(10, 26, 262, 216)

    def begin_round(self):
        dice = None if self.coach else random.Random(self.seed)
        programs = self.choose(self.specs(), 2)
        self.round = island.Tidy([task for spec in programs for task in island.tidy_tasks(spec, dice)])
        self.next_task()

    def next_task(self):
        self.choice, self.shown, self.green = 0, self.round.task["code"], True

    def option(self, row: int) -> pygame.Rect:
        height = 188 // len(self.round.task["options"])
        return pygame.Rect(278, 50 + row * (height + 2), 194, height)

    def play_handle(self, event):
        options = self.round.task["options"]
        step = self.move(event, UP, DOWN)
        if step:
            self.choice = (self.choice + step) % len(options)
            self.sound("move")
        elif self.is_enter(event):
            self.decide(options[self.choice])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for row, option in enumerate(options):
                if self.option(row).collidepoint(self.app.view.to_world(event.pos)):
                    self.choice = row
                    self.decide(option)
                    break

    def decide(self, option: str) -> None:
        """Put the lines into the program and run its test, as you would do it yourself."""
        task = self.round.task
        self.shown = task["code"].replace(task["old"], option, 1)
        text = self.pick(task["why"])
        if option != task["answer"]:
            note = task["notes"][option]
            self.green = bool(note)  # it does the same as before, but it is not better
            text = self.pick(note) if note else self.t("tidy_red", got=self.output(self.shown))
            text += f"\n{self.pick(task['why'])}"
        self.respond(self.round.answer(option), text)

    @staticmethod
    def output(code: str) -> str:
        """What the test sees: the printed text, or the name of the error."""
        found = judge.run(code, "prints") or judge.run(code, "error") or "?"
        return "`" + found.replace("\n", " / ")[:60] + "`"

    def review(self):
        return [self.pick(m["why"]) for m in self.round.missed][:4]

    def play_world(self, world):
        draw_panel(world, self.CODE)
        for row in range(len(self.round.task["options"])):
            edge = settings.ACCENT if row == self.choice else settings.PANEL_EDGE
            draw_panel(world, self.option(row), settings.PANEL_DARK, edge)
        if not self.feedback:
            size, (first, last) = self.size, self.round.task["lines"]
            step = size * 1.35
            rect = (
                self.CODE.x + 4,
                self.CODE.y + 6 + (first - 1) * step,
                self.CODE.w - 8,
                (last - first + 1) * step,
            )
            pygame.draw.rect(world, (92, 60, 70), rect, border_radius=2)
        pygame.draw.circle(world, settings.GOOD if self.green else settings.BAD, (285, 38), 5)
        self.draw_progress(world)

    @property
    def size(self) -> float:
        return self.code_size(self.shown, self.CODE.w - 16, self.CODE.h - 14, 8)

    def play_screen(self, screen):
        self.code(screen, self.shown, (self.CODE.x + 8, self.CODE.y + 6), self.size)
        good = not self.feedback or self.feedback[0]
        self.text(
            screen, self.t("tidy_green" if good else "tidy_test"), 7.5, settings.TEXT, midleft=(295, 38)
        )
        for row, option in enumerate(self.round.task["options"]):
            rect = self.option(row)
            size = self.code_size(option, rect.w - 12, rect.h - 8, 7.5)
            self.code(screen, option, (rect.x + 6, rect.y + 4), size)


ISLAND = {game.name: game for game in (MazeState, WindowState, RoutesState, TidyState)}
