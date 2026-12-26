"""Explains an answer in depth: the likely mistake, every step, the rule, and a similar task."""

import random

import pygame

from pyquest import settings
from pyquest.games import judge, mistakes
from pyquest.games.rules import question_right
from pyquest.states.base import State
from pyquest.states.watch import WatchState
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_panel
from pyquest.ui.rich import measure

PAGE = pygame.Rect(16, 27, 448, 225)
INNER = PAGE.w - 24
MOST = 92  # the highest that the box with the code gets


def program_of(question: dict) -> str:
    """The code of a question as a program that can be watched. A single value gets a print around it."""
    code = question.get("code", "")
    if question["kind"] in ("value", "type") and code:
        *before, last = code.split("\n")
        return "\n".join([*before, f"print({last})"])
    return code


class WhyState(State):
    """question is a question like in drills.toml; given is what the player typed.

    others are questions to go on with when Python cannot make a similar one.
    """

    key_repeat = True

    def __init__(self, app, question: dict, given: str, others=()):
        super().__init__(app)
        self.others, self.seed = [q for q in others if q["id"] != question["id"]], random.randrange(10**6)
        self.entry, self.scroll, self.limit = Entry(multiline=True), 0.0, 0.0
        self.show(question, given)

    def show(self, question: dict, given: str) -> None:
        """Explain this answer."""
        self.question, self.given, self.asking, self.scroll = question, given.strip(), False, 0.0
        self.right = question_right(question, given)
        self.mistake = None if self.right else mistakes.find(question, given)
        self.steps = judge.steps(question.get("code", "")) if question["kind"] != "error" else []
        self.next = self.similar()

    def similar(self) -> dict | None:
        """The question that comes next."""
        dice = random.Random(self.seed)
        self.seed += 1
        found = judge.similar(self.question, dice)
        if found:
            return found
        same = [q for q in self.others if q["kind"] == self.question["kind"]]
        return dice.choice(same or self.others) if self.others else None

    @property
    def program(self) -> str:
        return program_of(self.question)

    @property
    def has_glossary(self) -> bool:
        return not self.asking

    def glossary_words(self):
        glossary = self.app.glossary
        found = glossary.words_in([self.pick(self.question.get("why"))], [self.question.get("code", "")])
        best = self.word
        return ([best] if best else []) + [word for word in found if word is not best]

    @property
    def word(self) -> dict | None:
        """The word in the glossary that explains the mistake."""
        name = mistakes.WORD.get(self.mistake)
        if not name and self.question["kind"] == "error":
            name = self.question["answer"]
        return next((word for word in self.app.glossary.words if word["term"] == name), None)

    # --- input -------------------------------------------------------------------
    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE, pygame.K_TAB):
            self.sound("back")
            self.app.pop()
        elif self.asking:
            if (
                self.is_enter(event)
                and self.entry.text.strip()
                and not getattr(event, "mod", 0) & pygame.KMOD_SHIFT
            ):
                self.show(self.question, self.entry.clear())
                self.sound("right" if self.right else "wrong")
            else:
                self.entry.handle(event)
        elif self.is_enter(event):
            if self.next:
                self.sound("ok")
                self.question, self.asking = self.next, True
                self.entry.clear()
            else:
                self.sound("back")
                self.app.pop()
        elif self.pressed(event, pygame.K_F9) and self.program:
            self.sound("open")
            self.app.push(WatchState(self.app, self.program))
        elif self.pressed(event, pygame.K_DOWN, pygame.K_PAGEDOWN):
            self.scroll = min(self.limit, self.scroll + 30)
        elif self.pressed(event, pygame.K_UP, pygame.K_PAGEUP):
            self.scroll = max(0.0, self.scroll - 30)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0.0, min(self.limit, self.scroll - event.y * 20))

    # --- the explanation -------------------------------------------------------------
    def explanation(self) -> str:
        parts = []
        if self.right:
            parts.append(f"**{self.t('why_right')}**")
        elif reason := self.reason():
            parts.append(f"**{self.t('why_mistake')}:** {reason}")
        if len(self.steps) > 1:
            path = " → ".join(f"`{step}`" for step in self.steps)
            parts.append(f"**{self.t('why_steps')}:** {path}")
        elif self.question.get("code", "").count("\n"):
            parts.append(f"**{self.t('why_steps')}:** {self.t('why_watch')}")
        why = self.pick(self.question.get("why"))
        if self.question["kind"] == "error":
            why = f"{why} {self.app.texts.explain_error(self.question['answer'] + ':') or ''}".strip()
        if not why and self.word:
            why = self.pick(self.word)
        if why:
            parts.append(f"**{self.t('why_rule')}:** {why}")
        if self.word:
            chapter, lesson = self.word["lesson"].split("/")
            chapter = self.app.course.by_id[chapter]
            lesson = next(one for one in chapter.lessons if one.id == lesson)
            title = self.pick(chapter.title).split(":")[0]
            parts.append(f"**{self.t('why_lesson')}:** {self.pick(lesson.title)} ({title})")
        return "\n\n".join(parts)

    def reason(self) -> str:
        if self.mistake:
            return self.t(f"wrong_{self.mistake}")
        if self.question["kind"] == "error":
            mine = self.app.texts.explain_error(self.given + ":")
            if mine:
                return self.t("why_errors", given=self.given.replace("`", ""), mine=mine)
        if self.question["kind"] == "text":  # say what the other thing is, if the glossary knows it
            word = self.app.glossary.exact.get(self.given.strip("()`"))
            return self.t("why_errors", given=self.given, mine=self.pick(word)) if word else ""
        return self.t("why_unknown")

    # --- drawing ------------------------------------------------------------------
    @property
    def ask(self) -> str:
        return self.pick(self.question.get("ask")) or self.t(f"ask_{self.question['kind']}")

    def places(self) -> tuple[float, float, float, float]:
        """Below the question: the top of the code, its size and its height, and the top of the rest."""
        code = self.question.get("code", "")
        top = PAGE.y + 8 + measure(self.app, self.ask, INNER, 8) + 3
        if not code:
            return top, 0, 0, top
        size = self.code_size(code, INNER - 10, MOST - 8, 8.5)
        height = (code.count("\n") + 1) * size * 1.35 + 8
        return top, size, height, top + height + 6

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("town"), (0, 0))
        self.banner(world)
        key = "why_title_try" if self.asking else "why_title_right" if self.right else "why_title"
        self.heading(self.t(key), 12, midleft=(18, 11))
        draw_panel(world, PAGE)
        top, _, height, below = self.places()
        if height:
            pygame.draw.rect(
                world, settings.PANEL_DARK, (PAGE.x + 10, top, PAGE.w - 20, height), border_radius=2
            )
        if self.asking:
            box = (PAGE.x + 10, below, PAGE.w - 20, 5 + 13 * self.entry.rows)
            draw_panel(world, box, settings.PANEL_DARK, settings.ACCENT)

    def draw_screen(self, screen):
        x = PAGE.x + 12
        top, size, _, below = self.places()
        self.rich(screen, self.ask, (x, PAGE.y + 8, INNER, 40), 8, settings.INFO)
        if size:
            self.code(screen, self.question["code"], (x + 4, top + 4), size)
        if self.asking:
            if "options" in self.question:
                text = "   ".join(self.pick(option) for option in self.question["options"])
                self.text(screen, text, 8, settings.ACCENT, topleft=(x, below + 24))
            self.entry.draw(self, screen, (x + 4, below + 2, INNER - 8, 1 + 13 * self.entry.rows), 9)
            self.footer(screen, self.t("why_help_try"))
            return
        below = self.draw_answers(screen, below)
        text, room = self.explanation(), PAGE.bottom - below - 6
        self.limit = max(0.0, measure(self.app, text, INNER, 8) - room)
        self.rich(screen, text, (x, below, INNER, room), 8, scroll=self.scroll)
        if self.scroll < self.limit:
            self.text(screen, "▼", 8, settings.ACCENT, midright=(PAGE.right - 4, PAGE.bottom - 7))
        self.footer(screen, self.t("why_help" if self.question.get("code") else "why_help_plain"))

    def draw_answers(self, screen, y: float) -> float:
        """Both answers, one below the other. Returns where they end."""
        labels = (self.t("why_you"), self.t("why_python"))
        x, char = PAGE.x + 12, self.char_width(8)
        left = x + (max(map(len, labels)) + 1) * char
        room = int((PAGE.right - 10 - left) / char)
        rows = [(labels[1], self.question["answer"], settings.GOOD)]
        if not self.right:
            rows.insert(0, (labels[0], self.given or "-", settings.BAD))
        for label, answer, color in rows:
            self.text(screen, label, 8, settings.DIM, topleft=(x, y))
            for line in answer.split("\n")[:4]:
                self.text(
                    screen, line if len(line) <= room else line[: room - 1] + "…", 8, color, topleft=(left, y)
                )
                y += 11
        return y + 5
