"""The shooter: drills, boss fights and the review arcade."""

import math
import random

import pygame

from pyquest import settings
from pyquest.games.rules import Drill
from pyquest.states.base import HEIGHT
from pyquest.states.fight import Fight
from pyquest.states.game import GameState
from pyquest.states.why import program_of
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_bar, draw_panel

MONSTERS = (
    "Slime",
    "BlueBat",
    "Eye",
    "Flam",
    "Mushroom",
    "Octopus",
    "Owl",
    "Skull",
    "Snake",
    "SpiderRed",
    "Cyclope",
    "Beast",
    "Dragon",
    "Racoon",
    "Spirit",
    "Mole",
    "KappaGreen",
    "Fish",
    "Slime2",
    "Slime3",
)
GROUND = HEIGHT - 48
QUESTION = pygame.Rect(130, 30, 340, 118)


class DrillState(GameState):
    name = "drill"
    tutorial = "drill"  # also for the boss and the review arcade
    COUNT = 10
    SECONDS = 24  # until the monster arrives

    def __init__(self, app, chapter):
        super().__init__(app, chapter)
        self.entry, self.flight, self.boom = Entry(multiline=True), 0.0, 0.0
        self.fight = Fight(app)

    def questions(self) -> list[dict]:
        """This chapter's questions; missed ones first, and some from earlier chapters mixed in."""
        dice, missed = random.Random(self.seed), set(self.app.save.missed)
        own = self.chapter.drills[:]
        dice.shuffle(own)
        own.sort(key=lambda q: q["id"] not in missed)
        old = [q for c in self.app.course.on_map("town") if c.order < self.chapter.order for q in c.drills]
        count = round(self.COUNT * settings.OLD_QUESTION_SHARE) if self.chapter.order >= 3 else 0
        picked = own[: self.COUNT - count] + dice.sample(old, min(count, len(old)))
        dice.shuffle(picked)
        return picked

    def begin(self):
        self.fight.clear()
        super().begin()

    def end(self, won):
        self.fight.end(won)
        super().end(won)

    def update(self, dt):
        super().update(dt)
        self.fight.update(dt)

    def begin_round(self):
        self.round = Drill(self.chapter.drills if self.coach else self.questions())
        self.next_task()

    def next_task(self):
        self.entry.clear()
        self.flight = self.boom = 0.0
        self.monster = MONSTERS[(self.seed + self.round.index * 7) % len(MONSTERS)]

    @property
    def falls(self) -> bool:
        return not self.calm and not self.coach

    @property
    def seconds(self) -> float:
        """Long questions get more time: speed must never decide more than knowledge."""
        code = self.round.task.get("code", "")
        return self.SECONDS + code.count("\n") * 6

    def play_handle(self, event):
        if self.entry.handle(event):
            if event.type == pygame.TEXTINPUT:
                self.sound("type")
        elif self.is_enter(event) and self.entry.text.strip():
            self.submit(self.entry.text)

    def submit(self, text: str) -> None:
        question = self.round.task
        correct = self.round.answer(text)
        self.fight.answered(correct)
        if correct:
            if not self.coach:
                self.app.save.right(question["id"])
            self.sound("shot")
            self.boom = 0.01
            self.burst(66, self.monster_y() + 8, count=12 + 6 * self.fight.power)
        else:
            if not self.coach:
                self.app.save.miss(question["id"])
        self.respond(correct, self.explanation(question, correct), (question, text))

    @property
    def program(self) -> str:
        return program_of(self.round.task) if "\n" in self.round.task.get("code", "") else ""

    def explanation(self, question, correct: bool) -> str:
        why = self.pick(question.get("why"))
        if correct:
            return why
        answer = "\n".join(f"`{line}`" for line in question["answer"].split("\n"))
        return self.t("answer_was", answer=("\n" if "\n" in answer else "") + answer) + f"\n{why}"

    def monster_y(self) -> float:
        return 34 + self.flight * (GROUND - 60)

    def play_update(self, dt):
        if self.boom:
            self.boom += dt
        if self.falls and not self.feedback:
            self.flight += dt / self.seconds
            if self.flight >= 1:
                self.flight = 1.0
                self.submit("")

    def review(self):
        lines = []
        for question in self.round.missed[:4]:
            code = question.get("code", "").replace("\n", " / ") or self.pick(question.get("ask"))
            lines.append(
                f"`{code[:70]}` → `{question['answer']}`"
                if question.get("code")
                else f"{code} → `{question['answer']}`"
            )
        return lines

    # --- drawing ------------------------------------------------------------
    def play_world(self, world):
        art = self.app.art
        self.fight.draw_hero(world, 66, GROUND + 4)
        if not self.boom or self.boom < 0.15:
            image = pygame.transform.scale_by(art.monster(self.monster, self.time * 6), 2)
            y = self.monster_y() + (math.sin(self.time * 3) * 4 if not self.falls else 0)
            world.blit(image, (50, y))
        if self.boom:
            y = self.monster_y() + 16
            if self.boom < 0.15:
                self.fight.draw_shot(world, 66, GROUND - 30, y)
            elif self.boom < 0.6:
                picture = art.explosion((self.boom - 0.15) / 0.45)
                world.blit(picture, picture.get_rect(center=(66, y)))
        draw_panel(world, QUESTION)
        if not self.feedback:
            self.answer_box(world, 154, self.entry.rows)
        draw_bar(world, (QUESTION.x, 18, QUESTION.w, 6), *self.bar())

    def draw_world(self, world):
        super().draw_world(world)
        if self.phase == "play" and hasattr(self.round, "lives"):
            self.fight.draw_heart(world, self.round.lives)

    def news_line(self) -> tuple[str, tuple]:
        """The line above the question: right answers in a row, or that it is getting close."""
        if self.fight.combo > 2:
            return self.t("combo", count=self.fight.combo), settings.GOOD
        if getattr(self.round, "lives", 3) == 1:
            return self.t("last_heart"), settings.BAD
        return "", settings.TEXT

    def bar(self) -> tuple:
        """How far the round is, and the colour for it."""
        return self.round.index / len(self.round.tasks), settings.ACCENT

    def play_screen(self, screen):
        question = self.round.task
        news, color = self.news_line()
        if news and not self.coach:
            self.strip(screen, news, 9, 7.5, color, x=QUESTION.right - 60)
        ask = self.pick(question.get("ask")) or self.t(f"ask_{question['kind']}")
        used = self.rich(
            screen, ask, (QUESTION.x + 10, QUESTION.y + 7, QUESTION.w - 20, 60), 8.5, settings.INFO
        )
        code = question.get("code", "")
        size = self.code_size(code, QUESTION.w - 20, QUESTION.h - 20 - used, 9)
        self.code(screen, code, (QUESTION.x + 10, QUESTION.y + 12 + used), size)
        if "options" in question:
            text = "   ".join(self.pick(option) for option in question["options"])
            self.text(screen, text, 8, settings.ACCENT, midbottom=(QUESTION.centerx, QUESTION.bottom - 5))
        if not self.feedback:
            self.entry.draw(self, screen, (96, 156, 288, 1 + 13 * self.entry.rows), 9)
            keys = [self.t("type_answer")]
            if question["kind"] == "prints":
                keys.append(self.t("new_line"))
            if not self.falls:
                keys.append(f"({self.t('calm_on')})")
            self.footer(screen, self.t("tutorial_help") if self.coach else "    ".join(keys))


class ReviewState(DrillState):
    """Rounds made only of questions that were missed before."""

    name = "review"
    board = ""  # no points: these questions are different for everybody

    def __init__(self, app):
        super().__init__(app, app.course.chapters[1])

    def questions(self):
        course, save = self.app.course, self.app.save
        found = [course.questions[key] for key in save.due if key in course.questions]
        # When nothing is due today, the missed questions can be practised early.
        found = found or [course.questions[key] for key in save.missed if key in course.questions]
        found = found[:12]
        random.Random(self.seed).shuffle(found)
        return found

    def begin(self):
        if self.questions():
            super().begin()
        else:
            self.app.pop()

    def rules_text(self):
        save = self.app.save
        lines = [self.t("due_today", count=len(save.due)), self.t("missed_now", count=len(save.missed))]
        return "\n".join(f"- {line}" for line in [*lines, self.t("review_rule")])

    def reward(self):
        self.app.save["xp"] += 10
        return 10


class BossState(DrillState):
    """The chapter's boss: more questions, and it shoots back. Also the entry test of the next building."""

    name = "boss"
    music = "boss"
    COUNT = 12
    SECONDS = 28

    def __init__(self, app, chapter, unlocks=None):
        super().__init__(app, chapter)
        self.unlocks = unlocks

    @property
    def foe(self) -> str:
        """The name of the picture."""
        return self.chapter.boss

    def bar(self):
        return 1 - self.round.right / len(self.round.tasks), settings.BAD

    def shot_color(self, number: int) -> tuple:
        return 255, 120 + number * 50, 60 + number * 40

    @property
    def falls(self):
        return not self.coach

    @property
    def seconds(self):
        return super().seconds * (2 if self.calm else 1)

    def submit(self, text):
        super().submit(text)
        if self.feedback[0]:
            self.sound("explosion")
            self.fight.lose_piece(QUESTION.x + QUESTION.w * self.bar()[0], 22)
        else:
            self.sound("hit")

    def news_line(self):
        if self.round.right == len(self.round.tasks) - 1 and self.bar()[1] == settings.BAD:
            return self.t("last_hit"), settings.ACCENT
        return super().news_line()

    def reward(self):
        save = self.app.save
        if self.unlocks and self.unlocks.id not in save["opened"]:
            save["opened"].append(self.unlocks.id)
        gained = save.finish("bosses", self.chapter.id, 150)
        last = self.app.course.on_map("town")[-1]
        if self.chapter is last and self.app.course.finished(last, save) and not save["finale"]:
            from pyquest.states.finale import FinaleState

            save["finale"] = True
            self.app.replace(FinaleState(self.app))
        return gained

    def play_world(self, world):
        art = self.app.art
        image = art.boss(self.foe, self.time * 6, self.fight.right < 0.6)
        place = self.fight.boss_place(66, 72 + math.sin(self.time * 2) * 3)
        world.blit(image, image.get_rect(center=place))
        self.fight.draw_hero(world, 66, GROUND + 4)
        if not self.feedback:
            y = 100 + self.flight * (GROUND - 134)
            for i in range(3):
                pygame.draw.circle(world, self.shot_color(i), (66, y - i * 3), 5 - i)
        elif self.fight.right < 0.3:
            self.fight.draw_shot(world, 66, GROUND - 30, 80)
        draw_panel(world, QUESTION)
        if not self.feedback:
            self.answer_box(world, 154, self.entry.rows)
        draw_bar(world, (QUESTION.x, 16, QUESTION.w, 8), *self.bar())
        self.fight.draw_chips(world)

    def play_screen(self, screen):
        super().play_screen(screen)
        if self.fight.laughs():
            for number in range(3):
                x, y = 92 + number * 12, 46 - number * 8 - self.fight.wrong * 10
                self.text(screen, "ha", 9 + number, settings.BAD, center=(x, y))

    def draw_world(self, world):
        super().draw_world(world)
        if self.phase == "result" and self.fight.ended < 4:
            self.draw_end(world)
        if self.phase == "ready":
            image = self.app.art.boss(self.foe, self.time * 6)
            world.blit(image, image.get_rect(midbottom=(368, 234)))

    def draw_end(self, world) -> None:
        """The last picture of a fight: the boss breaks apart, or it stands there and laughs."""
        art, time = self.app.art, self.fight.ended
        if self.fight.won:
            if time < 1.2:
                image = art.boss(self.foe, 0, True).copy()
                image.set_alpha(round(255 * (1 - time / 1.2)))
                world.blit(image, image.get_rect(midbottom=(368, 214 + time * 14)))
            for number in range(4):
                share = (time - number * 0.25) / 0.45
                if 0 <= share < 1:
                    picture = art.explosion(share)
                    place = (350 + number * 23 % 50, 176 + number * 17 % 40)
                    world.blit(picture, picture.get_rect(center=place))
            jump = abs(math.sin(time * 7)) * 14 if self.fight.lively else 0
            hero = pygame.transform.scale_by(art.character(self.app.hero, "down"), 2)
            world.blit(hero, hero.get_rect(midbottom=(110, 204 - jump)))
        else:
            hop = abs(math.sin(time * 9)) * 5 if self.fight.lively else 0
            image = art.boss(self.foe, time * 6)
            world.blit(image, image.get_rect(midbottom=(368, 210 - hop)))
