"""The short crossing between two maps."""

import math

import pygame

from pyquest import settings
from pyquest.states.base import HEIGHT, WIDTH, State


class FerryState(State):
    music = "harbour"
    DURATION = 4.0

    def __init__(self, app, goal: str):
        super().__init__(app)
        self.goal, self.time = goal, 0.0
        maps = settings.MAPS
        self.back = maps.index(goal) < maps.index(app.save["map"])  # towards the first map

    def handle(self, event):
        if event.type == pygame.KEYDOWN and self.time > 0.4:
            self.time = self.DURATION

    def update(self, dt):
        self.time += dt
        if self.time >= self.DURATION:
            from pyquest.states.map import MapState

            self.app.save["map"] = self.goal
            self.app.replace(MapState(self.app, self.goal))

    def draw_world(self, world):
        art = self.app.art
        world.blit(art.backdrop("harbour", 6), (0, 0))
        island = "island" in (self.goal, self.app.save["map"])
        lighthouse = art.landmark("shipyard" if island else "lighthouse")
        share = self.time / self.DURATION
        if self.back:
            share = 1 - share
        world.blit(lighthouse, lighthouse.get_rect(midbottom=(40 - share * 90, HEIGHT - 92)))
        boat = art.landmark("ferry")
        if self.back:
            boat = pygame.transform.flip(boat, True, False)
        x, y = 40 + share * (WIDTH - 120), HEIGHT - 98 + math.sin(self.time * 4) * 2
        world.blit(boat, (x, y))
        world.blit(art.character(self.app.hero, "left" if self.back else "right"), (x + 34, y - 6))
        for i in range(12):
            wave = (i * 53 - self.time * 40) % WIDTH
            pygame.draw.line(
                world, (220, 244, 255), (wave, HEIGHT - 60 + i % 4 * 12), (wave + 9, HEIGHT - 60 + i % 4 * 12)
            )

    def draw_screen(self, screen):
        self.text(
            screen, self.t("ferry_to", place=self.t(self.goal)), 12, settings.TEXT, center=(WIDTH // 2, 40)
        )
