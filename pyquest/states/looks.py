"""Choose what your character looks like."""

import pygame

from pyquest import looks, settings
from pyquest.states.base import WIDTH, State
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

COLUMNS = 9
CELL = 44


class LooksState(State):
    """then: what goes on afterwards. The first choice has only the six outfits of the start."""

    opaque = False
    key_repeat = True

    def __init__(self, app, then=None):
        super().__init__(app)
        self.then, self.first = then, not app.save["look"]
        self.looks = looks.FIRST if self.first else looks.LOOKS
        self.columns = 6 if self.first else COLUMNS
        self.open = set(looks.unlocked(app.course, app.save))
        self.menu = Menu(len(self.looks), selected=self.looks.index(app.hero))
        self.time = 0.0

    @property
    def look(self) -> str:
        return self.looks[self.menu.selected]

    def handle(self, event):
        steps = {pygame.K_LEFT: -1, pygame.K_a: -1, pygame.K_RIGHT: 1, pygame.K_d: 1}
        steps |= {pygame.K_UP: -self.columns, pygame.K_w: -self.columns}
        steps |= {pygame.K_DOWN: self.columns, pygame.K_s: self.columns}
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif event.type == pygame.KEYDOWN and event.key in steps:
            goal = self.menu.selected + steps[event.key]
            if 0 <= goal < len(self.looks):
                self.menu.selected = goal
                self.sound("move")
        elif self.menu.handle(self, event):
            self.choose()

    def choose(self) -> None:
        if self.look not in self.open:
            self.sound("wrong")
            return
        self.sound("ok")
        self.app.save["look"] = self.look
        self.app.save.write()
        self.app.pop()
        if self.then:
            self.then()

    def update(self, dt):
        self.time += dt

    def need(self, look: str) -> str:
        """What is still to do for an outfit."""
        if look in looks.XP:
            return self.t("look_xp", count=looks.XP[look], now=self.app.save["xp"])
        what, count = looks.SPECIAL[look]
        return self.t(f"look_for_{what}", count=count)

    def draw_world(self, world):
        rows = -(-len(self.looks) // self.columns)
        width, height = self.columns * CELL + 20, rows * CELL + 62
        self.panel = pygame.Rect((WIDTH - width) // 2, (270 - height) // 2 - 6, width, height)
        draw_panel(world, self.panel)
        self.heading(self.t("look_title"), 12, center=(WIDTH // 2, self.panel.y + 15))
        for number, look in enumerate(self.looks):
            x = self.panel.x + 10 + number % self.columns * CELL
            y = self.panel.y + 28 + number // self.columns * CELL
            rect = self.menu.rects[number] = pygame.Rect(x + 2, y + 2, CELL - 4, CELL - 4)
            here = number == self.menu.selected
            draw_panel(world, rect, settings.PANEL_DARK, settings.ACCENT if here else settings.PANEL_EDGE)
            image = self.app.art.character(look, "down", self.time * 5 if here else 0)
            if look not in self.open:
                image = image.copy()
                image.fill((40, 40, 60, 255), special_flags=pygame.BLEND_RGBA_MULT)
            world.blit(pygame.transform.scale_by(image, 2), (rect.x + 4, rect.y + 4))
            if look == self.app.save["look"]:
                pygame.draw.circle(world, settings.GOOD, (rect.right - 5, rect.y + 5), 3)

    def draw_screen(self, screen):
        name = self.t(f"look_{self.look}")
        y = self.panel.bottom - 24
        self.text(screen, name, 9, settings.ACCENT, center=(WIDTH // 2, y))
        if self.look not in self.open:
            self.text(screen, self.need(self.look), 7.5, settings.INFO, center=(WIDTH // 2, y + 12))
        else:
            text = self.t("look_first" if self.first else "look_help")
            self.text(screen, text, 7.5, settings.DIM, center=(WIDTH // 2, y + 12))
