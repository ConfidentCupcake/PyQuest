"""The title screen: the game's name over the town at dusk, and a small menu."""

import math

import pygame

from pyquest import settings
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.states.options import OptionsState
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel
from pyquest.ui.text import pixel_logo


class TitleState(State):
    ITEMS = ("play", "scores", "players", "settings", "quit")
    music = "title"
    key_repeat = True

    def __init__(self, app):
        super().__init__(app)
        self.menu = Menu(len(self.ITEMS))
        self.time = 0.0  # seconds since the screen opened; drives the animation

    def enter(self):
        """Nobody plays without an account, once the game knows a Firebase project."""
        if self.app.cloud.needs_account:
            from pyquest.states.account import AccountState

            self.app.push(AccountState(self.app))

    @property
    def selected(self) -> int:
        return self.menu.selected

    def handle(self, event):
        if self.menu.handle(self, event):
            self.choose(self.ITEMS[self.menu.selected])
        elif self.pressed(event, pygame.K_ESCAPE):
            self.app.quit()

    def choose(self, item: str) -> None:
        self.sound("ok")
        if item == "play" and not self.app.save["name"]:
            from pyquest.states.players import NameState

            self.app.push(NameState(self.app, self.app.player, lambda: self.choose("play")))
        elif item == "play" and not self.app.save["look"]:
            from pyquest.states.looks import LooksState

            self.app.push(LooksState(self.app, lambda: self.choose("play")))
        elif item == "play" and self.is_new:
            from pyquest.states.modes import OfferState

            self.app.push(OfferState(self.app, lambda: self.choose("play")))
        elif item == "play":
            from pyquest.states.map import MapState

            self.app.push(MapState(self.app))
        elif item == "scores":
            from pyquest.states.scores import ScoresState

            self.app.push(ScoresState(self.app, "course/xp"))
        elif item == "players":
            from pyquest.states.players import PlayersState

            self.app.push(PlayersState(self.app))
        elif item == "settings":
            self.app.push(OptionsState(self.app))
        else:
            self.app.quit()

    @property
    def is_new(self) -> bool:
        """Nothing is done yet, and the placement test was not offered."""
        save = self.app.save
        return not (save["placement"] or save["xp"] or save["lessons"])

    def label(self, item: str) -> str:
        name = self.app.save["name"]
        return f"{self.t('player')}: {name}" if item == "players" and name else self.t(item)

    def update(self, dt):
        self.time += dt

    def draw_world(self, world):
        art = self.app.art
        world.blit(art.backdrop("night"), (0, 0))
        for number, name in enumerate(("observatory", "clocktower", "lighthouse")):
            picture = art.landmark(name)
            world.blit(picture, picture.get_rect(midbottom=((66, 138, 420)[number], HEIGHT - 48)))
        for x, sheet, tile in ((210, "town", 5), (300, "town", 28), (335, "town", 4), (30, "town", 4)):
            art.stand(world, sheet, tile, x, HEIGHT - 48)
        x = (self.time * 30) % (WIDTH + 60) - 30
        world.blit(art.character(self.app.hero, "right", self.time * 8), (x, HEIGHT - 58))
        world.blit(art.monster("Slime", self.time * 6), (x - 26, HEIGHT - 58))
        bob = round(math.sin(self.time * 2) * 3)  # the title floats 3 pixels up and down
        pixel_logo(world, self.app.fonts, settings.TITLE, 64, settings.ACCENT, center=(WIDTH // 2, 50 + bob))
        draw_panel(world, (WIDTH // 2 - 84, 112, 168, 94))
        for row, item in enumerate(self.ITEMS):
            chosen = row == self.menu.selected
            self.menu.rects[row] = self.heading(
                self.label(item),
                11,
                settings.ACCENT if chosen else settings.DIM,
                center=(WIDTH // 2, 125 + row * 17),
            ).inflate(30, 2)
            if chosen:
                world.blit(art.icon("Shuriken"), (WIDTH // 2 - 80, 117 + row * 17))

    def draw_screen(self, screen):
        self.text(screen, self.t("subtitle"), 10, settings.TEXT, center=(WIDTH // 2, 102))
        self.footer(screen, self.t("menu_help"))
        save, gym = self.app.save, self.app.course.on_map("town")[1]
        if save.due and not save.problem and self.app.course.finished(gym, save):
            text = self.t("due_title", count=len(save.due))
            self.strip(screen, text, 216, 8, settings.ACCENT)
        if self.app.save.problem:
            self.text(
                screen,
                self.t("save_broken", name=self.app.save.problem.name),
                7,
                settings.BAD,
                center=(WIDTH // 2, 214),
            )
