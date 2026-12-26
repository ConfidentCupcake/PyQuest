"""All chapters of all maps at a glance."""

import pygame

from pyquest import settings
from pyquest.states.base import WIDTH, State
from pyquest.states.certificate import CertificateState, finished_maps
from pyquest.ui.panel import draw_bar, draw_panel


# map, left edge, top
PARTS = (("town", 24, 42), ("harbour", 246, 42), ("island", 246, 162))
ROW = 12


class ProgressState(State):
    opaque = False

    def handle(self, event):
        if self.is_enter(event):
            from pyquest.states.skills import SkillsState

            self.sound("open")
            self.app.replace(SkillsState(self.app))
        elif self.pressed(event, pygame.K_c) and (found := finished_maps(self.app)):
            self.sound("open")
            self.app.replace(CertificateState(self.app, found[-1]))
        elif event.type == pygame.KEYDOWN:
            self.sound("back")
            self.app.pop()

    def draw_world(self, world):
        course, save = self.app.course, self.app.save
        draw_panel(world, (14, 8, 452, 254))
        self.heading(self.t("progress"), 12, center=(WIDTH // 2, 22))
        for name, x, top in PARTS:
            draw_bar(world, (x, top + 8, 206, 6), course.share_done(name, save), settings.GOOD)
            for row, chapter in enumerate(course.on_map(name)):
                y = top + 18 + row * ROW
                if course.finished(chapter, save):
                    world.blit(self.app.art.icon("GoldCup"), (x, y))
                else:
                    color = settings.ACCENT if course.can_enter(chapter, save) else settings.PANEL_EDGE
                    pygame.draw.rect(world, color, (x + 2, y + 3, 5, 5), 1)
                    if chapter.id in save["skipped"]:
                        pygame.draw.rect(world, settings.INFO, (x + 2, y + 5, 5, 1))

    def draw_screen(self, screen):
        course, save = self.app.course, self.app.save
        for name, x, top in PARTS:
            chapters = course.on_map(name)
            done = sum(course.finished(c, save) for c in chapters)
            count = self.t("finished_of", done=done, all=len(chapters))
            self.text(screen, f"{self.t(name)}: {count}", 8, settings.TEXT, midleft=(x, top))
            for row, chapter in enumerate(chapters):
                color = settings.TEXT if course.can_enter(chapter, save) else settings.DIM
                title = f"{chapter.number:>2} {self.pick(chapter.title)}"[:46]
                self.text(screen, title, 7, color, midleft=(x + 13, top + 24 + row * ROW))
        self.text(screen, self.t("missed_now", count=len(save.missed)), 8, settings.INFO, midleft=(246, 236))
        self.text(
            screen,
            f"{self.t('level', level=save.level)}   {save['xp']} XP",
            8,
            settings.ACCENT,
            midleft=(246, 247),
        )
        if save["skipped"]:
            text = self.t("skipped_note", count=len(save["skipped"]))
            self.text(screen, text, 7, settings.DIM, midright=(456, 236))
        keys = self.t("progress_help")
        if finished_maps(self.app):
            keys += "    " + self.t("certificate_key")
        self.footer(screen, keys)
