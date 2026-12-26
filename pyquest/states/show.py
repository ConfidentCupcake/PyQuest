"""Screens on which the player's own classes and functions move something: the café and the racetrack."""

import math

import pygame

from pyquest import settings
from pyquest.runner.checks import Messages
from pyquest.runner.python import command
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.ui.panel import draw_bar, draw_panel


class ShowState(State):
    """Runs the project's show.py, which reports events as JSON lines, and plays them one after another."""

    title = ""
    PACE = 2.4

    def __init__(self, app, project, folder, python):
        super().__init__(app)
        self.script = folder.path / "__pyquest_show__.py"
        self.script.write_text(project.show_code, encoding="utf-8")
        self.messages = Messages(command(python, self.script), folder.path, 20, "")
        self.events, self.index, self.clock, self.error = [], 0, 0.0, ""

    def close(self):
        self.messages.process.stop()
        self.script.unlink(missing_ok=True)

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE) or self.is_enter(event):
            self.app.pop()

    @property
    def event(self) -> dict | None:
        return self.events[self.index] if self.index < len(self.events) else None

    def update(self, dt):
        self.events += self.messages.poll()
        if not self.messages.running and self.messages.errors:
            self.error = self.messages.errors.strip().splitlines()[-1]
        self.clock += dt
        if self.event and self.clock > self.PACE and self.index + 1 < len(self.events):
            self.clock, self.index = 0.0, self.index + 1
            self.started()

    def started(self) -> None:
        """A new event begins."""

    def draw_screen(self, screen):
        if self.error:
            self.text(screen, self.error, 8, settings.BAD, center=(WIDTH // 2, HEIGHT - 26))
        self.footer(screen, self.t("show_help"))


class CoffeeShow(ShowState):
    """Events: {"drink", "paid", "change"}, {"error", "drink"} or {"report"}."""

    def started(self):
        self.sound("wrong" if "error" in self.event else "pour" if "drink" in self.event else "ok")

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("library"), (0, 0))
        self.heading(self.t("coffee_title"), 12, center=(WIDTH // 2, 16))
        x, y = 190, 70
        pygame.draw.rect(world, (60, 56, 78), (x, y, 100, 140), border_radius=5)
        pygame.draw.rect(world, (150, 60, 66), (x + 4, y + 4, 92, 40), border_radius=4)
        pygame.draw.rect(world, (24, 20, 34), (x + 16, y + 56, 68, 62), border_radius=3)
        pygame.draw.rect(world, (180, 180, 200), (x + 42, y + 50, 16, 12))
        event, broken = self.event, bool(self.event and "error" in self.event)
        pygame.draw.circle(world, settings.BAD if broken else settings.GOOD, (x + 84, y + 12), 4)
        draw_panel(world, (x + 10, y + 12, 64, 18), settings.PANEL_DARK)
        if event and "drink" in event and not broken:
            share = min(1.0, self.clock / 1.5)
            if share < 1:
                pygame.draw.rect(world, (120, 74, 44), (x + 48, y + 62, 4, 40))
            level = round(share * 18)
            pygame.draw.rect(world, (240, 240, 246), (x + 36, y + 92, 28, 24), border_radius=3)
            pygame.draw.rect(world, (240, 240, 246), (x + 63, y + 97, 7, 11), 2)
            pygame.draw.rect(world, (120, 74, 44), (x + 39, y + 114 - level, 22, level))
            for i in range(3 if share == 1 else 0):
                steam = math.sin(self.clock * 4 + i) * 3
                pygame.draw.line(
                    world, (220, 220, 235), (x + 42 + i * 8 + steam, y + 88), (x + 42 + i * 8, y + 78)
                )
        hero = pygame.transform.scale_by(self.app.art.character(self.app.hero, "right"), 3)
        world.blit(hero, (110, 174))
        draw_panel(world, (310, 70, 156, 130))

    def draw_screen(self, screen):
        event = self.event
        if event:
            label = event.get("drink", "")
            self.text(screen, str(label)[:12], 8, settings.ACCENT, center=(232, 91))
        for row, item in enumerate(self.events[max(0, self.index - 6) : self.index + 1]):
            text = f"{item.get('drink', '')}: " + (
                item["error"]
                if "error" in item
                else f"{item['paid'] / 100:.2f} € → {item['change'] / 100:.2f} €"
            )
            self.text(
                screen,
                text[:36],
                7.5,
                settings.BAD if "error" in item else settings.TEXT,
                topleft=(318, 78 + row * 16),
            )
        super().draw_screen(screen)


class RaceShow(ShowState):
    """Events: {"name", "count"}; the count of comparisons is the length of the way to the finish."""

    PACE = 0.0

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("ski", 12), (0, 0))
        self.banner(world)
        self.heading(self.t("race_title"), 12, center=(WIDTH // 2, 11))
        draw_panel(world, (24, 34, 432, 12 + 40 * max(1, len(self.events))))
        most = max((e["count"] for e in self.events), default=1)
        names = ("Eskimo", "FighterRed", "Samurai", "Knight", "Monk")
        for row, event in enumerate(self.events):
            y = 46 + row * 40
            share = min(1.0, self.clock / 6 * most / event["count"])
            draw_bar(world, (40, y + 24, 400, 5), share, settings.GOOD if share == 1 else settings.ACCENT)
            step = 0 if share == 1 else self.clock * 9
            image = self.app.art.character(names[row % len(names)], "right", step)
            world.blit(image, (32 + share * 392, y + 6))

    def draw_screen(self, screen):
        for row, event in enumerate(self.events):
            text = f"{event['name']}: {self.t('comparisons', count=event['count'])}"
            self.text(screen, text, 8, topleft=(40, 40 + row * 40))
        super().draw_screen(screen)

    def update(self, dt):
        clock = self.clock
        super().update(dt)
        self.clock = clock + dt * bool(self.events)


SHOWS = {"coffee": CoffeeShow, "race": RaceShow}
