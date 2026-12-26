"""Code Golf: solve a task with as few characters as possible."""

import dataclasses

import pygame

from pyquest import settings
from pyquest.games import golf
from pyquest.states.arcade import mix
from pyquest.states.base import WIDTH, State
from pyquest.states.play import EditorGame
from pyquest.states.scores import MEDALS, ScoresState
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

MOST = 1000  # points: this minus the characters
COLORS = (settings.PANEL_EDGE, MEDALS[2], MEDALS[1], MEDALS[0])
STARTER = "text = input()\nprint(text)\n"


def characters(save, task: dict) -> int:
    """The shortest solution of this player, or 0."""
    best = save.best(f"golf/{task['id']}")
    return MOST - best if best else 0


def earned(save, task: dict) -> int:
    count = characters(save, task)
    return golf.medal(task, count) if count else 0


class GolfMenu(State):
    """All tasks with their medals."""

    key_repeat = True
    ROW = 17

    def __init__(self, app):
        super().__init__(app)
        self.menu = Menu(len(golf.TASKS))
        self.menu.selected = next((i for i, t in enumerate(golf.TASKS) if not earned(app.save, t)), 0)

    @property
    def task(self) -> dict:
        return golf.TASKS[self.menu.selected]

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_TAB):
            self.sound("open")
            self.app.push(ScoresState(self.app, f"golf/{self.task['id']}"))
        elif self.menu.handle(self, event):
            self.sound("ok")
            self.app.push(GolfState(self.app, self.task))

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("factory"), (0, 0))
        self.banner(world)
        self.heading(self.t("game_golf"), 12, midleft=(12, 11))
        draw_panel(world, (8, 28, 236, 224))
        draw_panel(world, (250, 28, 222, 224))
        for row, task in enumerate(golf.TASKS):
            rect = self.menu.rects[row] = pygame.Rect(14, 36 + row * self.ROW, 224, self.ROW - 1)
            if row == self.menu.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)
            pygame.draw.circle(world, COLORS[earned(self.app.save, task)], (rect.x + 9, rect.centery), 5)
        for row, number in enumerate((3, 2, 1)):
            pygame.draw.circle(world, COLORS[number], (264, 190 + row * 14), 5)

    def draw_screen(self, screen):
        for row, task in enumerate(golf.TASKS):
            rect, count = self.menu.rects[row], characters(self.app.save, task)
            color = settings.TEXT if row == self.menu.selected else settings.DIM
            self.text(screen, self.pick(task["title"]), 8.5, color, midleft=(rect.x + 20, rect.centery))
            if count:
                self.text(screen, str(count), 8, settings.ACCENT, midright=(rect.right - 6, rect.centery))
        self.text(screen, self.pick(self.task["title"]), 10, settings.ACCENT, topleft=(260, 36))
        self.rich(screen, self.pick(self.task["task"]), (260, 54, 202, 124), 8)
        gold, silver = golf.limits(self.task)
        for row, text in enumerate(
            (self.t("golf_most", count=gold), self.t("golf_most", count=silver), self.t("golf_solved"))
        ):
            self.text(screen, text, 8, midleft=(276, 190 + row * 14))
        self.rich(screen, self.t("golf_counts"), (260, 228, 204, 22), 7, settings.DIM)
        self.footer(screen, self.t("golf_menu_help"))


class GolfState(EditorGame):
    """The editor on the left, the task and its examples on the right."""

    name, help = "golf", "help_golf"

    def __init__(self, app, task: dict):
        chapter = mix(app.course.chapters[:1], "drill", False)
        super().__init__(app, dataclasses.replace(chapter, games={"golf": [{**task, "starter": STARTER}]}))
        self.problem = task

    @property
    def board(self):
        return f"golf/{self.problem['id']}"

    @property
    def count(self) -> int:
        return golf.size(self.editor.text)

    def rules_text(self):
        gold, silver = golf.limits(self.problem)
        lines = [self.pick(self.problem["task"]), self.t("golf_counts")]
        return "\n".join(f"- {line}" for line in [*lines, self.t("golf_medals", gold=gold, silver=silver)])

    def start_code(self):
        self.launch("golf.py", {"code": self.editor.text, "inputs": self.spec["inputs"]})

    def play_update(self, dt):
        if not self.messages or self.feedback:
            return
        ended = not self.messages.running
        self.events += self.messages.poll()
        if ended:
            self.judge()

    def passed(self, number: int) -> bool | None:
        """Whether an example works, or None before it was tried."""
        if number >= len(self.events):
            return None
        return golf.same(self.events[number]["output"], self.spec["outputs"][number])

    def judge(self) -> None:
        trouble = self.trouble()
        self.messages.process.stop()
        self.messages = None
        wrong = [n for n in range(len(self.spec["inputs"])) if not self.passed(n)]
        if not wrong:
            self.solved = True
            medal = self.t(f"medal_{golf.MEDALS[golf.medal(self.spec, self.count)]}")
            self.respond(True, self.t("golf_done", count=self.count, medal=medal))
            return
        if wrong[0] >= len(self.events):
            self.note = trouble
        else:
            got = self.events[wrong[0]]["output"].strip().replace("\n", " / ")[:60]
            want = self.spec["outputs"][wrong[0]].replace("\n", " / ")[:60]
            given = self.spec["inputs"][wrong[0]]
            self.note = self.t("golf_wrong", given=f"`{given}`", got=f"`{got or '-'}`", want=f"`{want}`")
        self.sound("wrong")

    def rate(self, won):
        save = self.app.save
        self.points = max(1, MOST - self.count)
        self.record = save.score(self.board, self.points, right=1, all=1)
        medals = [earned(save, task) for task in golf.TASKS]
        info = {"medals": sum(map(bool, medals)), "gold": medals.count(3)}
        save.score("arcade/golf", sum(medals) * 10, **info)

    def reward(self):
        self.app.save.finish("practice", "arcade/golf", 0)
        return self.app.save.finish("practice", self.board, 20)

    def scene(self, world):
        for number in range(len(self.spec["inputs"])):
            passed = self.passed(number)
            color = settings.PANEL_EDGE if passed is None else settings.GOOD if passed else settings.BAD
            pygame.draw.circle(world, color, (279, 176 + number * 20), 4)

    def play_screen(self, screen):
        self.editor.draw(self, screen, self.EDITOR, 8, active=not self.messages)
        gold, silver = golf.limits(self.spec)
        count = self.count
        color = settings.ACCENT if count <= gold else settings.TEXT if count <= silver else settings.DIM
        self.text(screen, self.t("characters", count=count), 8, color, topleft=(14, 29))
        medals = self.t("golf_medals", gold=gold, silver=silver)
        self.text(screen, medals, 7, settings.DIM, topright=(250, 30))
        self.strip(screen, self.pick(self.spec["title"]), 13, 9, settings.ACCENT)
        self.rich(screen, self.note or self.pick(self.spec["task"]), (272, 31, 196, 124), 7.5)
        if self.feedback:
            return
        self.text(screen, self.t("golf_examples"), 7.5, settings.ACCENT, midleft=(272, 162))
        for number, (given, wanted) in enumerate(zip(self.spec["inputs"], self.spec["outputs"], strict=True)):
            wanted = wanted.replace("\n", " / ")
            line = f"{given} → {wanted}"
            line = line if len(line) <= 40 else line[:39] + "…"
            self.text(screen, line, 7, midleft=(288, 176 + number * 20))

    def draw_result(self, screen):
        gold, silver = golf.limits(self.problem)
        best = characters(self.app.save, self.problem)
        text = f"{self.t('characters', count=self.count)}    {self.t('golf_best', count=best)}"
        self.text(screen, text, 9, settings.ACCENT, center=(WIDTH // 2, 78))
        medals = self.t("golf_medals", gold=gold, silver=silver)
        xp = self.t("xp_gain", xp=self.gained) + "    " if self.gained else ""
        self.text(screen, xp + medals, 8, settings.GOOD, center=(WIDTH // 2, 91))
        y = 97
        for key, place in (("golf_short", "short"), ("golf_clear", "clear")):
            code = self.problem[place]
            self.text(screen, self.t(key, count=golf.size(code)), 7, settings.ACCENT, topleft=(74, y))
            height = 34 if place == "short" else 190 - y  # the rest of the page
            size = self.code_size(code, 332, height, 7.5)
            self.code(screen, code, (74, y + 10), size)
            y += 12 + (code.count("\n") + 1) * size * 1.35
        self.text(screen, self.t("golf_note"), 7, settings.INFO, center=(WIDTH // 2, 207))
