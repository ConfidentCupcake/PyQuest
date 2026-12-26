"""The coach plays the first task of a game together with you: one sentence, one key, one step."""

import math
import tomllib

import pygame

from pyquest import settings
from pyquest.games.rules import PLATES
from pyquest.states.base import ENTER_KEYS
from pyquest.ui.panel import draw_panel

with open(settings.CONTENT_DIR / "tutorials.toml", "rb") as file:
    TUTORIALS = tomllib.load(file)

KEYS = {
    "left": (pygame.K_LEFT, pygame.K_a),
    "right": (pygame.K_RIGHT, pygame.K_d),
    "up": (pygame.K_UP, pygame.K_w),
    "down": (pygame.K_DOWN, pygame.K_s),
    "enter": ENTER_KEYS,
    "space": (pygame.K_SPACE,),
    "tab": (pygame.K_TAB,),
    "f1": (pygame.K_F1,),
    "f5": (pygame.K_F5,),
    "f6": (pygame.K_F6,),
    "none": (),
}
FUNCTION_KEYS = range(pygame.K_F1, pygame.K_F12 + 1)
BOX = pygame.Rect(2, 1, 476, 25)
TEXT = pygame.Rect(BOX.x + 6, BOX.y + 2, 396, 21)
SIZE = 7.7


class Coach:
    """Shows the steps of one tutorial and lets only the keys through that the step is about."""

    def __init__(self, state, name: str):
        self.state, self.name, self.steps = state, name, TUTORIALS[name]["steps"]
        self.number, self.time, self.flash = 0, 0.0, 0.0

    @property
    def over(self) -> bool:
        return self.number >= len(self.steps)

    @property
    def step(self) -> dict:
        return self.steps[self.number]

    @property
    def reading(self) -> bool:
        """True while there is only something to read. Enter goes on."""
        return "keys" not in self.step

    def allows(self, event) -> bool:
        if event.type == pygame.TEXTINPUT:
            return "text" in self.step["keys"]
        shift = bool(getattr(event, "mod", 0) & pygame.KMOD_SHIFT)
        for name in self.step["keys"]:
            if name == "text":
                if event.key not in FUNCTION_KEYS and event.key not in ENTER_KEYS:
                    return True
            elif event.key in KEYS[name.removeprefix("shift+")] and shift == name.startswith("shift+"):
                return True
        return False

    def handle(self, event) -> bool:
        """True when the event is used up and must not reach the game."""
        if self.over or event.type not in (pygame.KEYDOWN, pygame.TEXTINPUT):
            return False
        if self.reading:
            if self.state.is_enter(event):
                self.next()
            return True
        if self.allows(event):
            return False
        if event.type == pygame.KEYDOWN and event.key not in (pygame.K_LSHIFT, pygame.K_RSHIFT):
            self.flash = 0.4
        return True

    def next(self) -> None:
        self.state.sound("ok")
        self.number += 1
        self.time = 0.0

    def check(self) -> None:
        """Go on when the player has done what the step asks for."""
        while not self.over and not self.reading and self.reached(self.step["until"]):
            self.next()

    def reached(self, condition: str) -> bool:
        entry = getattr(self.state, "entry", None)
        names = {"s": self.state, "r": getattr(self.state, "round", None), "PLATES": PLATES}
        return bool(eval(condition, names | {"typed": entry.text if entry else ""}))  # text of the course

    def update(self, dt: float) -> None:
        self.time += dt
        self.flash = max(0.0, self.flash - dt)

    # --- drawing -----------------------------------------------------------------
    @property
    def key_name(self) -> str:
        """What is written on the key at the right end of the box."""
        name = self.step.get("keys", ["enter"])[0]
        shift, name = name.startswith("shift+"), name.removeprefix("shift+")
        return "Shift+" * shift + (name.upper() if name[1:].isdigit() else self.state.t(f"key_{name}"))

    def draw_world(self, world) -> None:
        if self.over:
            return
        look = self.step.get("look")
        if look and self.time % 0.8 < 0.55:
            grow = 2 + round(2 * abs(math.sin(self.time * 4)))
            rect = pygame.Rect(look).inflate(grow * 2, grow * 2)
            pygame.draw.rect(world, settings.ACCENT, rect.clip(world.get_rect()), 2, border_radius=3)
        draw_panel(world, BOX, settings.PANEL_DARK, settings.BAD if self.flash else settings.INFO)

    def draw_screen(self, screen) -> None:
        if self.over:
            return
        state = self.state
        # The game's own words lie on the same layer, so the box has to be filled once more here.
        pygame.draw.rect(screen, settings.PANEL_DARK, state.app.view.rect_to_screen(BOX.inflate(-4, -4)))
        state.rich(screen, state.pick(self.step), TEXT, SIZE)
        middle = BOX.right - 36
        if self.key_name:
            cap = state.app.view.rect_to_screen((middle - 32, BOX.y + 3, 64, 12))
            edge = settings.ACCENT if self.time % 1 < 0.6 else settings.PANEL_EDGE
            pygame.draw.rect(screen, settings.PANEL, cap, border_radius=6)
            pygame.draw.rect(screen, edge, cap, state.app.view.scale, border_radius=6)
            state.text(screen, self.key_name, 7, settings.ACCENT, center=(middle, BOX.y + 9))
        count = f"{self.number + 1}/{len(self.steps)}"
        state.text(screen, count, 6, settings.DIM, center=(middle, BOX.y + 19.5))
