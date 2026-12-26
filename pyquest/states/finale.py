"""After the last boss of the town: every light goes on, and all your projects are listed."""

import random

import pygame

from pyquest import settings
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.ui.panel import draw_panel


class FinaleState(State):
    music = "finale"

    def __init__(self, app):
        super().__init__(app)
        self.time, self.sparks = 0.0, []

    def handle(self, event):
        if self.time > 1 and (self.is_enter(event) or self.pressed(event, pygame.K_ESCAPE)):
            self.app.pop()

    def update(self, dt):
        self.time += dt
        if random.random() < dt * 2:
            x, y = random.randint(40, WIDTH - 40), random.randint(30, 110)
            color = random.choice((settings.ACCENT, settings.GOOD, settings.BAD, settings.INFO))
            self.sparks += [
                [x, y, random.uniform(-60, 60), random.uniform(-60, 60), 1.0, color] for _ in range(30)
            ]
            self.sound("explosion")
        for spark in self.sparks:
            spark[0] += spark[2] * dt
            spark[1] += spark[3] * dt
            spark[4] -= dt
        self.sparks = [s for s in self.sparks if s[4] > 0]

    def draw_world(self, world):
        art = self.app.art
        world.blit(art.backdrop("night"), (0, 0))
        for number, name in enumerate(("observatory", "clocktower", "lighthouse")):
            picture = art.landmark(name)
            world.blit(picture, picture.get_rect(midbottom=((50, 430, 390)[number], HEIGHT - 48)))
        for x, y, *_, color in self.sparks:
            pygame.draw.rect(world, color, (x, y, 2, 2))
        self.heading(self.t("finale_title"), 22, center=(WIDTH // 2, 30))
        draw_panel(world, (110, 58, 250, 180))

    def draw_screen(self, screen):
        save = self.app.save
        self.text(screen, self.t("finale_text"), 9, settings.ACCENT, center=(235, 68))
        projects = [p for c in self.app.course.on_map("town") for p in c.projects if p.id in save["projects"]]
        for row, project in enumerate(projects[: int(self.time * 3)]):
            self.text(
                screen,
                f"{save['projects'][project.id]}  {self.pick(project.title)}",
                7,
                topleft=(122, 78 + row * 8),
            )
        self.text(screen, self.t("finale_ferry"), 9, settings.GOOD, center=(WIDTH // 2, HEIGHT - 20))
