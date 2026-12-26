"""What all mini-games share: ready screen, pause, lives, feedback and the result."""

import dataclasses
import random

import pygame

from pyquest import settings
from pyquest.scores import FULL, points
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.states.coach import TUTORIALS, Coach
from pyquest.states.watch import WatchState
from pyquest.states.why import WhyState
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel
from pyquest.ui.rich import measure


# The seconds for one answer at which the speed stops to give points. All other games: 40.
PAR = {
    "drill": 24,
    "boss": 28,
    "daily": 24,
    "sorter": 6,
    "scope": 30,
    "errors": 20,
    "flow": 20,
    "lines": 120,
    "machine": 240,
    "memory": 15,
    "labels": 6,
    "disguise": 45,
    "pipe": 45,
    "relay": 40,
    "tree": 12,
    "paint": 7,
    "sorting": 15,
    "wrap": 60,
    "git": 90,
    "detective": 120,
    "lab": 240,
    "maze": 300,
    "window": 60,
    "routes": 15,
    "tidy": 25,
    "trap": 240,
}


class PauseState(State):
    opaque = False
    ITEMS = ("resume", "restart", "leave")

    def __init__(self, app, game):
        super().__init__(app)
        self.game, self.menu = game, Menu(3)

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.app.pop()
        elif self.menu.handle(self, event):
            self.app.pop()
            if self.menu.selected == 1:
                self.game.begin()
            elif self.menu.selected == 2:
                self.app.pop()

    def draw_world(self, world):
        draw_panel(world, (150, 80, 180, 110))
        self.heading(self.t("paused"), 12, center=(WIDTH // 2, 98))
        for row, item in enumerate(self.ITEMS):
            color = settings.ACCENT if row == self.menu.selected else settings.DIM
            self.menu.rects[row] = self.heading(
                self.t(item), 12, color, center=(WIDTH // 2, 124 + row * 20)
            ).inflate(30, 4)


class GameState(State):
    """A mini-game. Subclasses set name and fill in begin_round and the play_ methods."""

    name = ""
    music = "game"
    help = ""  # a text key for the footer
    xp = 30
    tutorial = ""  # the name in content/tutorials.toml, if it is not the name of the game

    def __init__(self, app, chapter):
        super().__init__(app)
        self.chapter, self.phase, self.time, self.shake = chapter, "ready", 0.0, 0.0
        self.feedback = None  # (correct, text) after an answer
        self.asked = None  # (question, answer) of the last answer, for the page that explains it
        self.particles, self.gained, self.result = [], 0, None
        self.clock, self.points, self.record = 0.0, 0, False  # clock: thinking time, without the feedback
        self.seed = random.randrange(10**6)
        self.round_number = len(app.save["practice"])
        self.round, self.coach, self.taught = None, None, False

    # --- what a game fills in -------------------------------------------------
    def begin_round(self) -> None:
        """Create self.round from the chapter's content."""

    def play_handle(self, event) -> None: ...
    def play_update(self, dt: float) -> None: ...
    def play_world(self, world) -> None: ...
    def play_screen(self, screen) -> None: ...

    def rules_text(self) -> str:
        rounds = self.chapter.games.get(self.name) or [{}]
        rules = rounds[0].get("rules") or self.chapter.rules
        return "\n".join(f"- {self.pick(rule)}" for rule in rules)

    def score(self) -> tuple[int, int]:
        return self.round.right, len(getattr(self.round, "tasks", []))

    def review(self) -> list[str]:
        """Lines for the result screen about what went wrong."""
        return []

    def reward(self) -> int:
        """Store the win and return the XP it gave."""
        return self.app.save.finish("practice", f"{self.chapter.id}/{self.name}", self.xp)

    @property
    def board(self) -> str:
        """The high score board of this game."""
        return f"{self.chapter.id}/{self.name}"

    @property
    def full(self) -> int:
        """The points of a perfect round."""
        return FULL

    def result_title(self) -> str:
        return self.t("won" if self.result else "lost")

    def review_title(self) -> str:
        return self.t("review_these")

    def result_note(self) -> str:
        """Something else about this round, next to the XP."""
        return ""

    def details(self) -> dict:
        """What the high score board shows next to the points."""
        right, total = self.score()
        return {"right": right, "all": total}

    def rate(self, won: bool) -> None:
        """Work out the points of this round and keep them."""
        lives = getattr(self.round, "lives", 3) / 3  # the games with an editor have no lives to lose
        self.points = points(*self.score(), self.clock, PAR.get(self.name, 40), lives, won, self.full)
        self.record = self.app.save.score(self.board, self.points, **self.details())

    @property
    def has_glossary(self) -> bool:
        """Not while a question is open that counts."""
        return self.phase != "play" or bool(self.coach or self.feedback)

    def glossary_words(self):
        """After an answer: the words of the question and of its explanation."""
        task = getattr(self.round, "task", None)
        code = task.get("code", "") if isinstance(task, dict) else ""
        return self.app.glossary.words_in([self.feedback[1]], [code]) if self.feedback else []

    # --- the tutorial -----------------------------------------------------------
    @property
    def lesson_name(self) -> str:
        return self.tutorial or self.name

    @property
    def knows_it(self) -> bool:
        """True when this player has already seen the tutorial, or when there is none."""
        return self.lesson_name in self.app.save["tutorials"] or self.lesson_name not in TUTORIALS

    def start_tutorial(self) -> None:
        """One easy task, together with the coach. Nothing here counts."""
        spec, self.own_chapter = TUTORIALS[self.lesson_name], self.chapter
        self.chapter = dataclasses.replace(
            self.chapter,
            order=1,
            games={self.name: [spec], self.lesson_name: [spec]},
            drills=spec.get("drills", []),
        )
        self.coach = Coach(self, self.lesson_name)
        GameState.begin(self)

    def stop_tutorial(self) -> None:
        self.close()  # a program may still be running
        self.chapter, self.coach = self.own_chapter, None
        self.phase, self.feedback, self.particles, self.taught = "ready", None, [], True
        self.skip_tutorial()

    def skip_tutorial(self) -> None:
        if not self.knows_it:
            self.app.save["tutorials"].append(self.lesson_name)
            self.app.save.write()

    # --- the phases -------------------------------------------------------------
    def begin(self) -> None:
        self.phase, self.feedback, self.particles = "play", None, []
        self.seed += 1
        self.clock = 0.0
        self.begin_round()

    def end(self, won: bool) -> None:
        if self.coach:
            self.sound("win")
            self.stop_tutorial()
            return
        self.phase, self.result = "result", won
        before = self.app.save.level
        if self.board:
            self.rate(won)
        self.gained = self.reward() if won else 0
        self.levelled = self.app.save.level > before
        self.app.save.write()
        self.sound("level" if self.levelled else "win" if won else "lose")
        self.menu = Menu(3 if self.board else 2, selected=1 if won else 0)

    def handle(self, event):
        if self.phase == "ready":
            if self.pressed(event, pygame.K_F1) and self.lesson_name in TUTORIALS:
                self.sound("ok")
                self.start_tutorial()
            elif self.is_enter(event) and not self.knows_it:
                self.sound("ok")
                self.start_tutorial()
            elif self.is_enter(event) or self.pressed(event, pygame.K_TAB):
                self.sound("ok")
                self.skip_tutorial()
                self.begin()
            elif self.pressed(event, pygame.K_ESCAPE):
                self.sound("back")
                self.app.pop()
        elif self.phase == "result":
            if self.menu.handle(self, event):
                if self.menu.selected == 0:
                    self.begin()
                elif self.menu.selected == 2:
                    from pyquest.states.scores import ScoresState

                    self.sound("open")
                    self.app.push(ScoresState(self.app, self.board))
                else:
                    self.app.pop()
            elif self.pressed(event, pygame.K_ESCAPE):
                self.app.pop()
        elif self.coach:
            self.teach(event)
        elif self.pressed(event, pygame.K_ESCAPE):
            self.app.push(PauseState(self.app, self))
        elif self.feedback:
            if self.is_enter(event):
                self.after_feedback()
            elif self.pressed(event, pygame.K_TAB) and self.asked:
                self.explain_more()
            elif self.pressed(event, pygame.K_F9) and self.program:
                self.sound("open")
                self.app.push(WatchState(self.app, self.program))
        else:
            self.play_handle(event)

    def teach(self, event) -> None:
        """An event during the tutorial: the coach decides whether the game gets it."""
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.stop_tutorial()
        elif not self.coach.handle(event):
            if not self.feedback:
                self.play_handle(event)
            elif self.is_enter(event):
                self.after_feedback()
            if self.coach:
                self.coach.check()

    @property
    def program(self) -> str:
        """The code of the task, if it can be watched line by line after the answer."""
        return ""

    def explain_more(self) -> None:
        """Tab after an answer: what went wrong, step by step, and a similar task."""
        self.sound("open")
        self.app.push(WhyState(self.app, *self.asked, self.chapter.drills))

    def respond(self, correct: bool, text: str = "", asked=None) -> None:
        """Show whether an answer was right. The game waits until the player has read it."""
        self.asked = None if self.coach else asked
        self.feedback = (correct, text)
        self.sound("right" if correct else "wrong")
        if not correct:
            self.hurt()

    def after_feedback(self) -> None:
        self.feedback = None
        self.round.next()
        if self.round.over:
            self.end(self.round.won)
        else:
            self.next_task()

    def next_task(self) -> None:
        """Called when a new task appears."""

    def hurt(self) -> None:
        if self.app.save.options["shake"]:
            self.shake = 0.3

    def burst(self, x: float, y: float, color=settings.ACCENT, count: int = 18) -> None:
        for _ in range(count):
            self.particles.append(
                [x, y, random.uniform(-70, 70), random.uniform(-90, 20), random.uniform(0.3, 0.7), color]
            )

    def update(self, dt):
        self.time += dt
        self.shake = max(0.0, self.shake - dt)
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 180 * dt
            p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0]
        if self.phase == "play":
            if not self.feedback:
                self.clock += dt
            self.play_update(dt)
            if self.coach:
                self.coach.update(dt)
                self.coach.check()

    # --- drawing ------------------------------------------------------------------
    def draw_world(self, world):
        world.blit(self.app.art.backdrop(self.chapter.backdrop), (0, 0))
        if self.phase == "play":
            self.play_world(world)
            for x, y, *_, color in self.particles:
                pygame.draw.rect(world, color, (x, y, 2, 2))
            if hasattr(self.round, "lives"):
                most = getattr(self.round, "LIVES", 3)
                for i in range(most):
                    world.blit(self.app.art.heart(i < self.round.lives), (6 + i * 17, 5))
            if self.feedback:
                draw_panel(
                    world, self.feedback_rect(), edge=settings.GOOD if self.feedback[0] else settings.BAD
                )
            if self.shake:
                copy = world.copy()
                world.blit(copy, (random.randint(-3, 3), random.randint(-2, 2)))
            if self.coach:
                self.coach.draw_world(world)
        else:
            draw_panel(world, (60, 30, 360, 206))
            title = self.t(f"game_{self.name}") if self.phase == "ready" else self.result_title()
            self.heading(title, 22, center=(WIDTH // 2, 52))
            if self.phase == "result":
                items = ("again", "back", "scores")[: self.menu.count]
                for row, item in enumerate(items):
                    color = settings.ACCENT if row == self.menu.selected else settings.DIM
                    self.menu.rects[row] = self.heading(
                        self.t(item),
                        12,
                        color,
                        center=((130, 236, 346)[row] if self.board else 170 + row * 140, 220),
                    ).inflate(16, 6)

    def feedback_rect(self) -> pygame.Rect:
        """The answer box at the bottom. It grows upwards when there is more to read."""
        text = self.feedback[1] if self.feedback else ""
        height = max(62, round(measure(self.app, text, 340, 8)) + 32)
        return pygame.Rect(60, 248 - height, 360, height)

    def draw_screen(self, screen):
        if self.phase == "ready":
            self.rich(screen, f"**{self.t('goal')}:** {self.t(f'goal_{self.name}')}", (76, 74, 328, 40), 8.5)
            self.text(screen, self.t("rules"), 8.5, settings.ACCENT, topleft=(76, 104))
            self.rich(screen, self.rules_text(), (76, 118, 328, 112), 8)
            if self.taught:
                self.text(screen, self.t("tutorial_done"), 8.5, settings.GOOD, center=(WIDTH // 2, 227))
            if self.lesson_name not in TUTORIALS:
                self.footer(screen, self.t("start"))
            else:
                self.footer(screen, self.t("start_again" if self.knows_it else "start_first"))
        elif self.phase == "result":
            self.draw_result(screen)
        else:
            self.play_screen(screen)
            if self.feedback:
                self.draw_feedback(screen)
            elif self.help:
                self.footer(screen, self.t("tutorial_help" if self.coach else self.help))
            if self.coach:
                self.coach.draw_screen(screen)

    def draw_feedback(self, screen) -> None:
        rect = self.feedback_rect()
        correct, text = self.feedback
        # The game's own words lie on the same layer, so the box has to be filled once more here.
        pygame.draw.rect(screen, settings.PANEL, self.app.view.rect_to_screen(rect.inflate(-4, -4)))
        self.text(
            screen,
            ("✓ " if correct else "✗ ") + self.t("right" if correct else "wrong"),
            9,
            settings.GOOD if correct else settings.BAD,
            topleft=(rect.x + 10, rect.y + 5),
        )
        self.rich(screen, text, (rect.x + 10, rect.y + 18, rect.w - 20, rect.h - 30), 8)
        keys = [self.t("why_key")] if self.asked else []
        if self.program and not self.coach:
            keys.append(self.t("watch_key"))
        keys.append(self.t("go_on"))
        self.text(screen, "    ".join(keys), 7, settings.DIM, bottomright=(rect.right - 8, rect.bottom - 3))

    def draw_result(self, screen) -> None:
        right, total = self.score()
        if total:
            text = self.t("score", right=right, all=total)
            if self.board:
                best = self.t("best_so_far", points=self.app.save.best(self.board))
                best = self.t("new_best") if self.record else best
                text += f"    {self.t('points', points=self.points)}    {best}"
            color = settings.ACCENT if self.record else settings.TEXT
            self.text(screen, text, 9, color, center=(WIDTH // 2, 80))
        parts = [self.t("xp_gain", xp=self.gained)] if self.gained else []
        if self.levelled:
            parts.append(self.t("level_up", level=self.app.save.level))
        parts.append(self.result_note())
        text = "   ".join(part for part in parts if part)
        self.text(screen, text, 10, settings.GOOD, center=(WIDTH // 2, 96))
        lines = self.review()
        if lines:
            self.text(screen, self.review_title(), 8, settings.ACCENT, topleft=(76, 106))
            self.rich(screen, "\n".join(f"- {line}" for line in lines), (76, 119, 328, 88), 7.5)

    @property
    def calm(self) -> bool:
        """Calm mode is always on in the first two chapters, and everywhere if you choose it."""
        return self.app.save.options["calm"] or self.chapter.calm or self.chapter.order <= 2

    def center_text(self, screen, text: str, y: float, size: float = 8, color=settings.TEXT) -> None:
        self.text(screen, text, size, color, center=(WIDTH // 2, y))

    def answer_box(self, world, y: int = HEIGHT - 40, rows: int = 1) -> pygame.Rect:
        rect = pygame.Rect(90, y, 300, 5 + 13 * rows)
        draw_panel(world, rect, settings.PANEL_DARK, settings.ACCENT)
        return rect
