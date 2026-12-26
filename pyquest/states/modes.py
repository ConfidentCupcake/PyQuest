"""Rounds with rules of their own: endless boss, survival, boss rush, daily challenge, placement test."""

import calendar
import random
from datetime import date

import pygame

from pyquest import settings
from pyquest.games import judge, rules
from pyquest.states.arcade import mix
from pyquest.states.base import WIDTH, State
from pyquest.states.drill import BossState, DrillState
from pyquest.states.message import MessageState
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

MOST = 1000  # points: no board of the Arcade takes more
VERSIONS = ("beginner", "expert")
BEGINNER = 6  # the beginner version of the daily challenge asks about so many buildings
SHOTS = ((255, 150, 70), (120, 220, 120), (110, 190, 255), (230, 130, 255), (255, 90, 110))


def open_chapters(app) -> list:
    """The buildings whose topics somebody can know already."""
    course, save = app.course, app.save
    town = [c for c in course.on_map("town") if course.is_open(c, save) or c.id in save["skipped"]]
    return town + [
        c for name in settings.MAPS[1:] if course.map_open(name, save) for c in course.on_map(name)
    ]


class Source:
    """An endless supply of questions. Nothing comes twice before everything was asked once."""

    def __init__(self, questions: list[dict], seed: int):
        self.questions, self.dice, self.used, self.again = questions, random.Random(seed), set(), False

    def next(self, difficulty, choice: int = 8) -> dict:
        """One of the unused questions with the smallest difficulty(question), or close to it."""
        fresh = [q for q in self.questions if q["id"] not in self.used]
        if not fresh:
            fresh, self.used, self.again = self.questions, set(), True
        self.dice.shuffle(fresh)
        nearest = sorted(fresh, key=difficulty)[:choice]
        most = difficulty(nearest[0]) + 0.5
        question = self.dice.choice([q for q in nearest if difficulty(q) <= most])
        self.used.add(question["id"])
        # In the second lap the same questions come with other numbers and texts.
        return (judge.similar(question, self.dice) or question) if self.again else question


# --- rounds without an end -----------------------------------------------------------------
class Stages:
    """For games that go on until the last life: a new stage begins after every few tasks."""

    STAGE = 5  # tasks until the next stage
    news = 0.0  # seconds for which a new stage is announced

    @property
    def stage(self) -> int:
        answered = self.round.index - self.round.over  # after the last answer no new stage begins
        return max(0, answered) // self.STAGE + 1

    def announce(self) -> None:
        self.news = 1.8
        self.sound("level")

    def next_task(self):
        super().next_task()
        if not self.coach and self.round.index and self.round.index % self.STAGE == 0:
            self.announce()

    def play_update(self, dt):
        self.news = max(0.0, self.news - dt)
        super().play_update(dt)

    def score(self):
        return self.round.right, self.round.index

    def rate(self, won):
        self.points = min(MOST, self.round.right * 10)
        self.record = self.app.save.score(self.board, self.points, right=self.round.right, stage=self.stage)

    def end(self, won):
        super().end(won or (not self.coach and self.round.right >= self.STAGE))

    def result_title(self):
        return self.t("round_over")

    def result_note(self):
        return self.t("stage", number=self.stage)

    def play_screen(self, screen):
        super().play_screen(screen)
        if not self.coach:
            self.strip(screen, self.t("stage", number=self.stage), 10, 8, settings.ACCENT, x=96)
        if self.news and not self.feedback:
            self.strip(screen, self.t("stage_new", number=self.stage), 212, 13, settings.ACCENT)


class EndlessState(Stages, BossState):
    """The boss shoots faster after every few questions. It ends with the last life."""

    name = "endless"
    FASTEST = 0.4

    def begin_round(self):
        if self.coach:
            super().begin_round()
            return
        source = Source(self.chapter.drills[:], self.seed)

        def question(number: int) -> dict:
            wanted = min(3, number // self.STAGE + 1)
            return source.next(lambda q: abs(q.get("level", 1) - wanted))

        self.round = rules.Endless(question)
        self.next_task()

    @property
    def seconds(self):
        """Every stage is a tenth faster. The extra time for long questions never gets less."""
        if self.calm or self.coach:
            return super().seconds
        lines = self.round.task.get("code", "").count("\n")
        return self.SECONDS * max(self.FASTEST, 0.9 ** (self.stage - 1)) + lines * 6

    def rules_text(self):
        return "\n".join(f"- {self.t(f'endless_rule_{n}', count=self.STAGE)}" for n in (1, 2, 3))

    def bar(self):
        return self.round.index % self.STAGE / self.STAGE, settings.ACCENT

    def shot_color(self, number: int):
        return SHOTS[(self.stage - 1) % len(SHOTS)] if number == 0 else super().shot_color(number)

    def reward(self):
        return self.app.save.finish("practice", f"{self.chapter.id}/{self.name}", self.xp)


# --- survival --------------------------------------------------------------------------------
class SurvivalState(DrillState):
    """All topics together. The questions get harder, and after ten right answers there is help."""

    name = "survival"
    board = "arcade/survival"
    HELP = 10

    def __init__(self, app):
        super().__init__(app, mix(open_chapters(app), "drill", app.save["arcade"]["calm"]))
        order = {c.id: number for number, c in enumerate(open_chapters(app))}
        self.place = {q["id"]: order[q["id"].split(":")[0]] / len(order) for q in self.chapter.drills}

    def difficulty(self, question) -> float:
        """From 1 (easy, from the first building) to 4 (hard, from the last one)."""
        return question.get("level", 1) + self.place[question["id"]]

    def begin_round(self):
        if self.coach:
            super().begin_round()
            return
        source, self.skips, self.slow, self.helped = Source(self.chapter.drills[:], self.seed), 0, 0, 0

        def question(number: int) -> dict:
            wanted = 1 + 3 * min(1.0, number / 50)
            return source.next(lambda q: abs(self.difficulty(q) - wanted), 12)

        self.round = rules.Endless(question)
        self.next_task()

    @property
    def seconds(self):
        return super().seconds * (1.5 if not self.coach and self.slow else 1)

    def play_handle(self, event):
        if not self.coach and self.skips and self.pressed(event, pygame.K_TAB):
            self.skips -= 1
            self.sound("switch")
            self.round.next()
            self.next_task()
        else:
            super().play_handle(event)

    def after_feedback(self):
        if not self.coach:
            self.slow = max(0, self.slow - 1)
        super().after_feedback()
        if self.phase == "play" and not self.coach and self.round.right // self.HELP > self.helped:
            self.helped += 1
            self.app.push(HelpState(self.app, self))

    def rules_text(self):
        return "\n".join(f"- {self.t(f'survival_rule_{n}', count=self.HELP)}" for n in (1, 2, 3))

    def bar(self):
        return self.round.right % self.HELP / self.HELP, settings.ACCENT

    score = EndlessState.score
    result_title = EndlessState.result_title

    def rate(self, won):
        self.points = min(MOST, self.round.right * 10)
        self.record = self.app.save.score(self.board, self.points, right=self.round.right)

    def end(self, won):
        super().end(won or (not self.coach and self.round.right >= 5))

    def play_screen(self, screen):
        super().play_screen(screen)
        if self.coach or self.feedback:
            return
        parts = [self.t("right_so_far", count=self.round.right)]
        if self.slow:
            parts.append(self.t("slow_for", count=self.slow))
        if self.skips:
            parts.append(self.t("skip_key", count=self.skips))
        self.strip(screen, "    ".join(parts), 234, 8, settings.ACCENT)


class HelpState(State):
    """Choose one of three helps."""

    opaque = False
    ITEMS = ("heart", "time", "skip")

    def __init__(self, app, game):
        super().__init__(app)
        self.game = game
        full = game.round.lives >= game.round.LIVES
        self.menu = Menu(len(self.ITEMS), [0] if full else [])

    def handle(self, event):
        if self.menu.handle(self, event):
            game, item = self.game, self.ITEMS[self.menu.selected]
            if item == "heart":
                game.round.lives += 1
            elif item == "time":
                game.slow = 10
            else:
                game.skips += 1
            self.sound("level")
            self.app.pop()

    def draw_world(self, world):
        draw_panel(world, (90, 70, 300, 130))
        self.heading(self.t("help_title"), 13, center=(WIDTH // 2, 90))
        for row, item in enumerate(self.ITEMS):
            chosen = row == self.menu.selected
            color = (
                settings.ACCENT
                if chosen
                else settings.PANEL_EDGE
                if row in self.menu.blocked
                else settings.DIM
            )
            text = self.t(f"help_{item}_full" if row in self.menu.blocked else f"help_{item}")
            rect = self.heading(text, 9.5, color, center=(WIDTH // 2, 120 + row * 24))
            self.menu.rects[row] = rect.inflate(30, 6)


# --- all bosses in a row ------------------------------------------------------------------------
class RushState(BossState):
    """Every boss that you have beaten, one after the other, with three lives for all of them."""

    name = "rush"
    board = "arcade/rush"
    EACH = 4  # questions for one boss

    def __init__(self, app):
        self.bosses = self.beaten(app)
        super().__init__(app, mix(self.bosses, "drill", app.save["arcade"]["calm"]))

    @staticmethod
    def beaten(app) -> list:
        free = app.save.options["free_play"]
        return [c for c in app.course.chapters if free or c.id in app.save["bosses"]]

    @property
    def number(self) -> int:
        return min(len(self.bosses) - 1, self.round.index // self.EACH) if self.round else 0

    @property
    def foe(self) -> str:
        return self.bosses[0 if self.coach else self.number].boss

    @property
    def done(self) -> int:
        """So many bosses are beaten in this round."""
        return self.round.index // self.EACH

    def questions(self):
        dice, picked = random.Random(self.seed), []
        for chapter in self.bosses:
            level = sorted(chapter.drills, key=lambda q: (abs(q.get("level", 1) - 2), dice.random()))
            picked += dice.sample(level[:12], self.EACH)
        return picked

    def after_feedback(self):
        before = self.round.index
        super().after_feedback()
        if self.phase == "play" and not self.coach and self.round.index % self.EACH == 0 and before:
            self.sound("explosion")
            following = self.pick(self.bosses[self.number].title).split(":")[0]
            text = self.t("rush_next", done=self.done, all=len(self.bosses), name=following)
            self.app.push(MessageState(self.app, self.t("rush_beaten"), text))

    def rules_text(self):
        count = len(self.bosses)
        return "\n".join(f"- {self.t(f'rush_rule_{n}', bosses=count, count=self.EACH)}" for n in (1, 2, 3))

    def bar(self):
        return 1 - self.round.index % self.EACH / self.EACH, settings.BAD

    def rate(self, won):
        """40 points for every boss, and a little more for a quick round."""
        speed = max(0.0, 1 - self.clock / max(1, self.round.index) / self.SECONDS)
        self.points = min(MOST, self.done * 40 + round(39 * speed)) if self.done else 0
        info = {"beaten": self.done, "of": len(self.bosses), "seconds": round(self.clock)}
        self.record = self.app.save.score(self.board, self.points, **info)

    def reward(self):
        return self.app.save.finish("practice", "arcade/rush", 100)

    def result_note(self):
        return self.t("info_rush", beaten=self.done, seconds=round(self.clock))


# --- the daily challenge ---------------------------------------------------------------------------
def daily_questions(course, day: str, version: str) -> list[dict]:
    """The same ten questions for everybody, chosen only by the day."""
    beginner = version == "beginner"
    chapters = course.on_map("town")[:BEGINNER] if beginner else course.chapters
    levels = (1, 2) if beginner else (2, 3)
    pool = [q for c in chapters for q in c.drills if q.get("level", 1) in levels]
    picked = random.Random(f"{day}/{version}").sample(sorted(pool, key=lambda q: q["id"]), 10)
    return sorted(picked, key=lambda q: (q.get("level", 1), q["id"]))


class DailyRound(DrillState):
    """Ten questions. Only the first try of the day counts."""

    name = "daily"

    def __init__(self, app, version: str):
        super().__init__(app, mix(app.course.on_map("town")[:1], "drill", app.save["arcade"]["calm"]))
        self.version, self.day = version, app.save.today()
        self.counts = self.day not in app.save["daily"][version]

    @property
    def board(self):
        return f"daily/{self.day}/{self.version}" if self.counts else ""

    def questions(self):
        return daily_questions(self.app.course, self.day, self.version)

    def begin_round(self):
        if not self.coach:
            tries = self.app.save["daily"][self.version]
            self.counts = self.day not in tries
            if self.counts:
                tries[self.day] = 0  # leaving in the middle is a try as well
                self.app.save.write()
        super().begin_round()

    def rate(self, won):
        super().rate(won)
        self.app.save["daily"][self.version][self.day] = self.points

    def rules_text(self):
        first = "daily_rule_1" if self.counts else "daily_again"
        return "\n".join(f"- {self.t(key)}" for key in (first, "daily_rule_2", f"daily_{self.version}_text"))

    def reward(self):
        if not self.counts:
            return 0
        self.app.save["xp"] += 20
        return 20


class DailyState(State):
    """The calendar of the daily challenge."""

    key_repeat = True

    def __init__(self, app):
        super().__init__(app)
        today = date.fromisoformat(app.save.today())
        self.menu, self.year, self.month = Menu(len(VERSIONS)), today.year, today.month

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            step = -1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1
            month = self.year * 12 + self.month - 1 + step
            today = date.fromisoformat(self.app.save.today())
            if today.year * 12 + today.month - 13 <= month < today.year * 12 + today.month:
                self.sound("switch")
                self.year, self.month = month // 12, month % 12 + 1
        elif self.pressed(event, pygame.K_TAB):
            from pyquest.states.scores import ScoresState

            self.sound("open")
            board = f"daily/{self.app.save.today()}/{VERSIONS[self.menu.selected]}"
            self.app.push(ScoresState(self.app, board))
        elif self.menu.handle(self, event):
            self.sound("ok")
            self.app.push(DailyRound(self.app, VERSIONS[self.menu.selected]))

    def streak(self) -> int:
        """Days in a row up to today, or up to yesterday while today is still open."""
        played = {day for version in VERSIONS for day in self.app.save["daily"][version]}
        back = 0 if self.app.save.today() in played else -1
        count = 0
        while self.app.save.after(back - count) in played:
            count += 1
        return count

    def day_rect(self, week: int, weekday: int) -> pygame.Rect:
        return pygame.Rect(232 + weekday * 32, 70 + week * 26, 30, 24)

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("factory"), (0, 0))
        self.banner(world)
        self.heading(self.t("game_daily"), 12, midleft=(12, 11))
        draw_panel(world, (8, 28, 212, 224))
        draw_panel(world, (224, 28, 248, 224))
        for row, version in enumerate(VERSIONS):
            rect = self.menu.rects[row] = pygame.Rect(16, 36 + row * 66, 196, 60)
            chosen = row == self.menu.selected
            draw_panel(world, rect, settings.PANEL_DARK, settings.ACCENT if chosen else settings.PANEL_EDGE)
            self.heading(
                self.t(f"daily_{version}"),
                11,
                settings.ACCENT if chosen else settings.DIM,
                topleft=(24, rect.y + 6),
            )
        today, daily = self.app.save.today(), self.app.save["daily"]
        for week, days in enumerate(calendar.monthcalendar(self.year, self.month)):
            for weekday, day in enumerate(days):
                if day:
                    rect, key = self.day_rect(week, weekday), f"{self.year}-{self.month:02}-{day:02}"
                    edge = settings.ACCENT if key == today else settings.PANEL_EDGE
                    draw_panel(world, rect, settings.PANEL_DARK, edge)
                    for number, version in enumerate(VERSIONS):
                        if key in daily[version]:
                            color = settings.GOOD if number == 0 else settings.INFO
                            pygame.draw.circle(
                                world, color, (rect.right - 7 - number * 8, rect.bottom - 7), 3
                            )

    def draw_screen(self, screen):
        today, daily = self.app.save.today(), self.app.save["daily"]
        for row, version in enumerate(VERSIONS):
            rect = pygame.Rect(16, 36 + row * 66, 196, 60)
            points = daily[version].get(today)
            text = self.t("daily_open") if points is None else self.t("daily_done", points=points)
            color = settings.TEXT if points is None else settings.GOOD
            self.rich(screen, self.t(f"daily_{version}_text"), (24, rect.y + 22, 182, 24), 7, settings.DIM)
            self.text(screen, text, 8, color, midleft=(24, rect.bottom - 9))
        self.rich(screen, self.t("daily_text"), (18, 176, 192, 48), 7.5)
        self.text(screen, self.t("daily_streak", days=self.streak()), 9, settings.ACCENT, midleft=(18, 240))
        months, days = self.t("months").split(), self.t("weekdays").split()
        name = f"{months[self.month - 1]} {self.year}"
        self.text(screen, f"< {name} >", 9, settings.ACCENT, center=(348, 42))
        for weekday, day in enumerate(days):
            self.text(screen, day, 7, settings.DIM, center=(self.day_rect(0, weekday).centerx, 60))
        for week, numbers in enumerate(calendar.monthcalendar(self.year, self.month)):
            for weekday, number in enumerate(numbers):
                if number:
                    rect = self.day_rect(week, weekday)
                    self.text(screen, str(number), 7.5, topleft=(rect.x + 4, rect.y + 2))
        for number, version in enumerate(VERSIONS):
            color = settings.GOOD if number == 0 else settings.INFO
            text = f"● {self.t(f'daily_{version}')}"
            self.text(screen, text, 7, color, midleft=(236 + number * 90, 240))
        self.footer(screen, self.t("daily_help"))


# --- the placement test --------------------------------------------------------------------------
class PlacementState(DrillState):
    """Eighteen questions that get harder or easier. They say in which building to begin."""

    name = "placement"
    board = ""
    falls = False

    def __init__(self, app):
        super().__init__(app, app.course.chapters[0])
        self.town = app.course.on_map("town")

    @property
    def lesson_name(self):
        return ""  # this is no game to learn first

    def begin_round(self):
        dice, used = random.Random(self.seed), set()

        def question(place: int) -> dict:
            fresh = [q for q in self.town[place - 1].drills if q["id"] not in used and "options" not in q]
            dice.shuffle(fresh)
            found = min(fresh, key=lambda q: abs(q.get("level", 1) - 2))
            used.add(found["id"])
            return found

        self.round = rules.Placement(question, len(self.town))
        self.next_task()

    def play_handle(self, event):
        if self.is_enter(event) and not self.entry.text.strip():
            self.submit("")  # "I do not know this"
        else:
            super().play_handle(event)

    def bar(self):
        return self.round.index / self.round.COUNT, settings.ACCENT

    def score(self):
        return self.round.right, self.round.COUNT

    def reward(self):
        """Open everything up to the right building. What is jumped over gives no XP."""
        save, course, result = self.app.save, self.app.course, self.round.result
        self.start = self.town[result - 1]
        for chapter in self.town[:result]:
            if not course.is_open(chapter, save):
                save["opened"].append(chapter.id)
            if chapter is not self.start and not course.finished(chapter, save):
                if chapter.id not in save["skipped"]:
                    save["skipped"].append(chapter.id)
        if self.start.id in save["skipped"]:
            save["skipped"].remove(self.start.id)
        save["placement"] = save.today()
        return 0

    def rules_text(self):
        return "\n".join(
            f"- {self.t(f'placement_rule_{n}', count=rules.Placement.COUNT)}" for n in (1, 2, 3, 4)
        )

    def result_title(self):
        return self.t("placement_done")

    def review_title(self):
        return ""

    def review(self):
        lines = [self.t("placement_start", name=self.pick(self.start.title))]
        missed = list(dict.fromkeys(q["id"].split(":")[0] for q in self.round.missed))
        weak = [c for c in self.town if c.id in missed and c.order < self.start.order]
        if weak:
            names = ", ".join(self.pick(c.title).partition(":")[2].strip() for c in weak[:4])
            lines.append(self.t("placement_repeat", names=names))
        return [*lines, self.t("placement_note")]

    def play_screen(self, screen):
        super().play_screen(screen)
        if not self.feedback:
            self.strip(screen, self.t("placement_skip"), 240, 7.5, settings.INFO)


class OfferState(State):
    """New players choose: begin at the start, or show what they already know."""

    opaque = False
    ITEMS = ("offer_new", "offer_test")

    def __init__(self, app, then):
        super().__init__(app)
        self.then, self.menu = then, Menu(2)

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.menu.handle(self, event):
            self.sound("ok")
            self.app.save["placement"] = "no"  # it stays in the settings
            self.app.save.write()
            self.app.pop()
            self.then()
            if self.menu.selected == 1:
                self.app.push(PlacementState(self.app))

    def draw_world(self, world):
        draw_panel(world, (70, 70, 340, 130))
        self.heading(self.t("offer_title"), 13, center=(WIDTH // 2, 90))
        for row, item in enumerate(self.ITEMS):
            color = settings.ACCENT if row == self.menu.selected else settings.DIM
            rect = self.heading(self.t(item), 9.5, color, center=(WIDTH // 2, 142 + row * 24))
            self.menu.rects[row] = rect.inflate(30, 6)

    def draw_screen(self, screen):
        self.rich(screen, self.t("offer_text"), (86, 104, 308, 30), 8)
