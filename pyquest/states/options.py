"""The settings screen."""

import pygame

from pyquest import settings
from pyquest.states.base import WIDTH, State
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel


class OptionsState(State):
    ROWS = (
        "language",
        "music",
        "sound",
        "text_size",
        "calm",
        "shake",
        "night",
        "free_play",
        "own_highlighter",
        "placement",
    )
    LABELS = {"sound": "sounds"}
    opaque = False
    key_repeat = True

    def __init__(self, app):
        super().__init__(app)
        self.menu = Menu(len(self.ROWS))
        self.note = ""

    def close(self):
        self.app.save.write()

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.menu.handle(self, event) or self.pressed(event, pygame.K_RIGHT, pygame.K_d):
            self.change(1)
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a):
            self.change(-1)

    def change(self, step: int) -> None:
        options, row = self.app.save.options, self.ROWS[self.menu.selected]
        self.note = ""
        if row == "placement":
            from pyquest.states.modes import PlacementState

            self.sound("ok")
            self.app.replace(PlacementState(self.app))
            return
        if row == "language":
            place = settings.LANGUAGES.index(options["language"]) + step
            options["language"] = settings.LANGUAGES[place % len(settings.LANGUAGES)]
            self.app.texts.language = options["language"]
        elif row in ("music", "sound"):
            options[row] = max(0, min(10, options[row] + step))
            self.app.audio.apply_volume()
        elif row == "text_size":
            sizes = (100, 125, 150)
            options[row] = sizes[(sizes.index(options[row]) + step) % 3]
        elif row == "own_highlighter" and "highlighter" not in self.app.save["projects"]:
            self.note = self.t("highlighter_first")
        else:
            options[row] = not options[row]
        self.sound("switch")

    def value(self, row: str) -> str:
        if row == "placement":
            return self.t("placement_go")
        value = self.app.save.options[row]
        if row == "language":
            return {"en": "English", "de": "Deutsch"}[value]
        if isinstance(value, bool):
            return self.t("on" if value else "off")
        return f"{value} %" if row == "text_size" else str(value)

    def draw_world(self, world):
        draw_panel(world, (80, 24, 320, 216))
        self.heading(self.t("settings"), 12, center=(WIDTH // 2, 40))
        for row in range(len(self.ROWS)):
            self.menu.rects[row] = pygame.Rect(92, 52 + row * 16, 296, 15)
            if row == self.menu.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, self.menu.rects[row], border_radius=2)

    def draw_screen(self, screen):
        for row, name in enumerate(self.ROWS):
            y, chosen = 59.5 + row * 16, row == self.menu.selected
            color = settings.TEXT if chosen else settings.DIM
            self.text(screen, self.t(self.LABELS.get(name, name)), 9, color, midleft=(100, y))
            value = f"< {self.value(name)} >" if chosen else self.value(name)
            self.text(screen, value, 9, settings.ACCENT if chosen else settings.TEXT, midright=(380, y))
        self.text(
            screen,
            self.note or self.t("settings_help"),
            7,
            settings.BAD if self.note else settings.DIM,
            center=(WIDTH // 2, 229),
        )
