"""One scene of the story: two people talk. Enter goes on, Esc skips the scene."""

import math

import pygame

from pyquest import settings
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.ui.panel import draw_panel

FLOOR = HEIGHT - 48
BOX = pygame.Rect(40, 24, 400, 74)
SPEED = 45  # letters per second


class StoryState(State):
    def __init__(self, app, scene: dict):
        super().__init__(app)
        self.scene, self.number, self.time = scene, 0, 0.0
        self.music = scene.get("music")

    @property
    def line(self) -> dict:
        return self.scene["lines"][self.number]

    @property
    def words(self) -> str:
        return self.pick(self.line["say"]).replace("{name}", self.app.save["name"] or "PyQuest")

    def close(self):
        """Also after Esc: a scene comes only once."""
        if self.scene["when"] not in self.app.save["story"]:
            self.app.save["story"].append(self.scene["when"])
            self.app.save.write()

    def handle(self, event):
        click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif click or self.is_enter(event) or self.pressed(event, pygame.K_SPACE):
            if self.time * SPEED < len(self.words):
                self.time = len(self.words) / SPEED + 0.01  # the whole text at once
            elif self.number + 1 < len(self.scene["lines"]):
                self.number, self.time = self.number + 1, 0.0
                self.sound("move")
            else:
                self.sound("ok")
                self.app.pop()

    def update(self, dt):
        self.time += dt

    def picture(self, name: str, facing: str, talks: bool) -> pygame.Surface:
        art, step = self.app.art, self.app.time * 6 if talks else 0
        if name.startswith("monster:"):
            image = pygame.transform.scale_by(art.monster(name.split(":")[1], self.app.time * 5), 4)
            return image if facing == "right" else pygame.transform.flip(image, True, False)
        return pygame.transform.scale_by(
            art.character(self.app.hero if name == "hero" else name, facing, step), 4
        )

    def draw_world(self, world):
        world.blit(self.app.art.backdrop(self.scene.get("backdrop", "town")), (0, 0))
        left, right = self.scene["left"], self.scene["right"]
        for name, x, facing in ((left, 90, "right"), (right, WIDTH - 154, "left")):
            talks = self.line["who"] == ("left" if name == left else "right")
            image = self.picture(name, facing, talks)
            bob = abs(math.sin(self.app.time * 6)) * 3 if talks else 0
            if name.startswith("monster:"):
                bob += 8 + math.sin(self.app.time * 2) * 4
            world.blit(image, (x, FLOOR - 60 - bob))
        draw_panel(world, BOX)
        x = 122 if self.line["who"] == "left" else WIDTH - 122
        points = [(x - 7, BOX.bottom - 2), (x + 7, BOX.bottom - 2), (x, BOX.bottom + 9)]
        pygame.draw.polygon(world, settings.PANEL, points)

    def draw_screen(self, screen):
        name = self.scene[f"{self.line['who']}_name"]
        name = self.app.save["name"] if name == "hero" else self.pick(name)
        self.text(screen, name, 9, settings.ACCENT, topleft=(BOX.x + 12, BOX.y + 7))
        shown = self.words[: int(self.time * SPEED) + 1]
        self.rich(screen, shown, (BOX.x + 12, BOX.y + 21, BOX.w - 24, 50), 8.5)
        self.footer(screen, self.t("story_help"))
