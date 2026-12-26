"""How well you know every topic, and what to practise next."""

import pygame

from pyquest import settings, skills
from pyquest.states.base import State
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_bar, draw_panel

ROW = 12


def color(value: float) -> tuple:
    return settings.GOOD if value >= 0.75 else settings.ACCENT if value >= 0.4 else settings.BAD


class SkillsState(State):
    key_repeat = True

    def __init__(self, app):
        super().__init__(app)
        course, save = app.course, app.save
        self.columns = course.sides
        self.chapters = [c for column in self.columns for c in column]
        self.menu = Menu(len(self.chapters))
        self.load()
        first = self.weak or [c for c in self.chapters if course.is_open(c, save)]
        self.menu.selected = self.chapters.index(first[0])

    def load(self) -> None:
        course, save = self.app.course, self.app.save
        self.values = skills.overview(course, save)
        self.strong, self.weak = skills.strongest(course, save), skills.weakest(course, save)

    def enter(self):
        self.load()  # after a round in the shooter

    @property
    def chapter(self):
        return self.chapters[self.menu.selected]

    def is_open(self, chapter) -> bool:
        course, save = self.app.course, self.app.save
        return course.can_enter(chapter, save)

    def handle(self, event):
        town = len(self.columns[0])
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            row = self.menu.selected
            other = row - town if row >= town else min(row, len(self.columns[1]) - 1) + town
            self.menu.selected = other
            self.sound("move")
        elif self.menu.handle(self, event):
            if not self.is_open(self.chapter):
                self.sound("wrong")
                return
            from pyquest.states.drill import DrillState

            self.sound("ok")
            self.app.push(DrillState(self.app, self.chapter))

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("night"), (0, 0))
        self.banner(world)
        self.heading(self.t("skills"), 12, midleft=(12, 11))
        draw_panel(world, (6, 28, 232, 224))
        draw_panel(world, (242, 28, 232, 156))
        draw_panel(world, (242, 188, 232, 64))
        number = 0
        for column, chapters in enumerate(self.columns):
            for row, chapter in enumerate(chapters):
                rect = pygame.Rect(11 + column * 236, 35 + row * ROW, 222, ROW - 1)
                self.menu.rects[number] = rect
                if number == self.menu.selected:
                    pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)
                value = self.values.get(chapter.id, 0)
                draw_bar(world, (rect.right - 74, rect.y + 4, 48, 5), value, color(value))
                number += 1

    def draw_screen(self, screen):
        for number, chapter in enumerate(self.chapters):
            rect, value = self.menu.rects[number], self.values.get(chapter.id)
            shade = settings.TEXT if value is not None or number == self.menu.selected else settings.DIM
            title = self.pick(chapter.title)
            room = int((rect.w - 82) / self.char_width(7))
            title = title if len(title) <= room else title[: room - 1] + "…"
            self.text(screen, title, 7, shade, midleft=(rect.x + 4, rect.centery))
            text = "-" if value is None else f"{value:.0%}"
            self.text(screen, text, 7, shade, midright=(rect.right - 2, rect.centery))
        for x, key, chapters in ((250, "strengths", self.strong), (250, "practise_next", self.weak)):
            y = 196 if key == "strengths" else 213
            self.text(screen, self.t(key), 8, settings.ACCENT, midleft=(x, y))
            names = ", ".join(self.pick(c.title).split(":")[0] for c in chapters) or "-"
            self.rich(screen, names, (x, y + 5, 216, 10), 7)
        self.rich(screen, self.t("skills_text"), (250, 233, 216, 18), 6, settings.DIM)
        self.footer(screen, self.t("skills_help"))
