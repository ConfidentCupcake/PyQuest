"""The glossary: every Python word in one simple sentence, with an example and a typical mistake."""

import pygame

from pyquest import settings
from pyquest.states.base import State
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_panel
from pyquest.ui.rich import measure

LIST = pygame.Rect(6, 27, 146, 225)
PAGE = pygame.Rect(156, 27, 318, 225)
ROW = 11
SHOWN = (LIST.h - 30) // ROW
INNER = PAGE.w - 20


class GlossaryState(State):
    """first holds the words of the page the player comes from. They stand at the top of the list."""

    key_repeat = True

    def __init__(self, app, first=(), word: dict | None = None):
        super().__init__(app)
        self.entry, self.first = Entry(limit=24), list(first)
        self.selected, self.scroll, self.rects = 0, 0, {}
        if word:
            self.selected = next(i for i, other in enumerate(self.words) if other is word)

    @property
    def words(self) -> list[dict]:
        found = self.app.glossary.search(self.entry.text)
        if self.entry.text.strip():
            return found
        return self.first + [w for w in found if not any(w is other for other in self.first)]

    @property
    def word(self) -> dict | None:
        words = self.words
        return words[min(self.selected, len(words) - 1)] if words else None

    @property
    def place(self) -> tuple:
        """The chapter and the lesson that teach the selected word."""
        chapter, lesson = self.word["lesson"].split("/")
        chapter = self.app.course.by_id[chapter]
        return chapter, next(one for one in chapter.lessons if one.id == lesson)

    # --- input -----------------------------------------------------------------
    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_UP, pygame.K_DOWN):
            self.go(1 if event.key == pygame.K_DOWN else -1)
        elif self.pressed(event, pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            self.go(SHOWN if event.key == pygame.K_PAGEDOWN else -SHOWN)
        elif event.type == pygame.MOUSEWHEEL:
            self.go(-event.y)
        elif self.is_enter(event):
            self.open_lesson()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = self.app.view.to_world(event.pos)
            for number, rect in self.rects.items():
                if rect.collidepoint(point):
                    self.selected = number
                    self.sound("move")
        else:
            before = self.entry.text
            self.entry.handle(event)
            if self.entry.text != before:
                self.selected = self.scroll = 0

    def go(self, step: int) -> None:
        last = max(0, len(self.words) - 1)
        place = max(0, min(last, min(self.selected, last) + step))
        if place != self.selected:
            self.selected = place
            self.sound("move")

    def open_lesson(self) -> None:
        """Read the lesson about this word, or go back to it if the player comes from there."""
        from pyquest.states.lesson import LessonState

        if not self.word:
            return
        chapter, lesson = self.place
        below = self.app.states[-2] if len(self.app.states) > 1 else None
        if isinstance(below, LessonState) and below.lesson is lesson:
            self.app.pop()
        elif self.app.course.is_open(chapter, self.app.save):
            self.sound("open")
            self.app.replace(LessonState(self.app, chapter, lesson))
        else:
            self.sound("wrong")

    def update(self, dt):
        self.scroll = max(min(self.scroll, self.selected), self.selected - SHOWN + 1, 0)

    # --- drawing -----------------------------------------------------------------
    def draw_world(self, world):
        world.blit(self.app.art.backdrop("town"), (0, 0))
        self.banner(world)
        self.heading(self.t("glossary"), 12, midleft=(8, 11))
        draw_panel(world, LIST)
        draw_panel(world, (LIST.x + 5, LIST.y + 5, LIST.w - 10, 15), settings.PANEL_DARK, settings.ACCENT)
        draw_panel(world, PAGE)
        self.rects.clear()
        for row, number in enumerate(range(self.scroll, min(len(self.words), self.scroll + SHOWN))):
            rect = pygame.Rect(LIST.x + 5, LIST.y + 25 + row * ROW, LIST.w - 10, ROW - 1)
            self.rects[number] = rect
            if number == self.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)
        if self.word:
            self.heading(self.word["term"], 14, midleft=(PAGE.x + 10, PAGE.y + 14))
            y, _, height = self.code_place()
            pygame.draw.rect(
                world, settings.PANEL_DARK, (PAGE.x + 8, y, PAGE.w - 16, height), border_radius=2
            )

    def code_place(self) -> tuple[float, float, float]:
        """The top of the box with the example, its text size and its height, output included."""
        word = self.word
        y = PAGE.y + 28 + measure(self.app, self.pick(word), INNER, 8) + 4
        rows = word["code"].count("\n") + word["out"].count("\n") + 3.6
        rest = measure(self.app, self.pick(word["bad"]), INNER, 8) + 44
        room = PAGE.bottom - y - rest
        size = min(8, (room - 8) / rows / 1.35)
        size = self.code_size(word["code"], INNER - 8, 10**6, size)
        return y, size, rows * size * 1.35 + 8

    def draw_screen(self, screen):
        words = self.words
        self.entry.draw(self, screen, (LIST.x + 9, LIST.y + 6, LIST.w - 18, 13), 8, "? ")
        if not self.entry.text:
            self.text(screen, self.t("glossary_search"), 7, settings.DIM, midleft=(LIST.x + 24, LIST.y + 12))
        special = len(self.first) if not self.entry.text.strip() else 0
        for number, rect in self.rects.items():
            known = self.app.course.is_open(self.chapter_of(words[number]), self.app.save)
            color = settings.ACCENT if number < special else settings.TEXT if known else settings.DIM
            self.text(screen, words[number]["term"], 8, color, midleft=(rect.x + 4, rect.centery))
        if self.scroll + SHOWN < len(words):
            self.text(screen, "▼", 7, settings.DIM, midright=(LIST.right - 5, LIST.bottom - 5))
        self.footer(screen, self.t("glossary_help"))
        if not words:
            self.rich(screen, self.t("glossary_none"), (PAGE.x + 10, PAGE.y + 12, INNER, 60), 8)
            return
        self.draw_word(screen)

    def chapter_of(self, word: dict):
        return self.app.course.by_id[word["lesson"].split("/")[0]]

    def draw_word(self, screen) -> None:
        word, x = self.word, PAGE.x + 10
        self.rich(screen, self.pick(word), (x, PAGE.y + 28, INNER, 60), 8)
        y, size, height = self.code_place()
        self.code(screen, word["code"], (x + 3, y + 4), size)
        step = size * 1.35
        below = y + 4 + (word["code"].count("\n") + 1) * step
        self.text(screen, self.t("output"), size * 0.85, settings.DIM, topleft=(x + 3, below + step * 0.6))
        for row, line in enumerate(word["out"].split("\n")):
            self.text(screen, line, size, settings.GOOD, topleft=(x + 3, below + (row + 1.6) * step))
        y += height + 5
        self.text(screen, self.t("glossary_mistake"), 8, settings.BAD, topleft=(x, y))
        self.rich(screen, self.pick(word["bad"]), (x, y + 11, INNER, 60), 8)
        chapter, lesson = self.place
        key = "glossary_lesson" if self.app.course.is_open(chapter, self.app.save) else "glossary_later"
        building = self.pick(chapter.title).split(":")[0]
        text = self.t(key, lesson=self.pick(lesson.title), building=building)
        self.text(screen, text, 7, settings.INFO, bottomleft=(x, PAGE.bottom - 5))
