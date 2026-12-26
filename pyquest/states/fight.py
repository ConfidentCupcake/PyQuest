"""What a fight looks like: thrusts, stumbling, laughing, flying hearts. The shooter and the boss use it."""

import math
import random

import pygame

from pyquest import settings

WHITE = (250, 250, 250)


class Fight:
    """Remembers how long ago something happened and moves the pictures accordingly.

    With "shake" switched off in the settings nothing jumps or trembles; colours and counters stay.
    """

    def __init__(self, app):
        self.app = app
        self.clear()

    def clear(self) -> None:
        self.combo, self.right, self.wrong, self.ended = 0, 9.0, 9.0, 9.0  # seconds since it happened
        self.won, self.chips = False, []

    @property
    def lively(self) -> bool:
        return self.app.save.options["shake"]

    @property
    def power(self) -> int:
        """How big an attack is: 1 at first, 4 after many right answers in a row."""
        return min(4, 1 + self.combo // 3)

    def answered(self, correct: bool) -> None:
        self.combo = self.combo + 1 if correct else 0
        if correct:
            self.right = 0.0
        else:
            self.wrong = 0.0

    def end(self, won: bool) -> None:
        self.ended, self.won = 0.0, won

    def lose_piece(self, x: float, y: float) -> None:
        """A piece breaks out of the boss's life bar and falls down."""
        for _ in range(10 if self.lively else 0):
            self.chips.append(
                [x + random.uniform(-6, 6), y, random.uniform(-30, 30), random.uniform(-50, 0), 0.9]
            )

    def update(self, dt: float) -> None:
        self.right, self.wrong, self.ended = self.right + dt, self.wrong + dt, self.ended + dt
        for chip in self.chips:
            chip[0] += chip[2] * dt
            chip[1] += chip[3] * dt
            chip[3] += 260 * dt
            chip[4] -= dt
        self.chips = [chip for chip in self.chips if chip[4] > 0]

    # --- the hero ------------------------------------------------------------------
    def draw_hero(self, world, x: float, floor: float) -> None:
        """Steps forward for an attack, is thrown back by a hit, and jumps after a victory."""
        image = pygame.transform.scale_by(self.app.art.character(self.app.hero, "up"), 2)
        if self.lively:
            if self.right < 0.3:
                floor -= math.sin(self.right / 0.3 * math.pi) * (6 + 3 * self.power)
            elif self.wrong < 0.7:
                share = self.wrong / 0.7
                x += math.sin(share * math.pi) * 18
                floor -= math.sin(share * math.pi) * 12
                image = pygame.transform.rotate(image, 90 * round((1 - share) * 4))
        if self.wrong < 0.25:
            image = image.copy()
            image.fill((120, 30, 30), special_flags=pygame.BLEND_RGB_ADD)
        world.blit(image, image.get_rect(midbottom=(x, floor)))

    def draw_shot(self, world, x: float, start: float, end: float) -> None:
        """The attack: wider with every few right answers in a row."""
        for number, color in enumerate((settings.ACCENT, WHITE)[: 1 + (self.power > 2)]):
            width = self.power * 2 - 1 - number * 3
            pygame.draw.line(world, color, (x, start), (x, end), max(1, width))

    # --- the boss ------------------------------------------------------------------
    def boss_place(self, x: float, y: float) -> tuple[float, float]:
        """It stumbles back after a hit, and hops when it laughs."""
        if self.lively and 0.15 < self.right < 0.75:
            share = (self.right - 0.15) / 0.6
            x += math.sin(share * 25) * 5 * (1 - share)
            y -= math.sin(share * math.pi) * (4 + 2 * self.power)
        elif self.lively and self.wrong < 0.9:
            y -= abs(math.sin(self.wrong * 14)) * 5
        return x, y

    def laughs(self) -> bool:
        return self.wrong < 0.9

    def draw_chips(self, world) -> None:
        for x, y, *_ in self.chips:
            pygame.draw.rect(world, settings.BAD, (x, y, 3, 3))

    # --- hearts ----------------------------------------------------------------------
    def draw_heart(self, world, lives: int) -> None:
        """The heart that was just lost breaks in two; the last one beats."""
        art = self.app.art
        if self.wrong < 0.8:
            heart, x = art.heart(True), 6 + lives * 17
            fall = 60 * self.wrong**2 if self.lively else 0
            for side in (0, 1):
                half = heart.subsurface((side * 8, 0, 8, 16))
                world.blit(half, (x + side * 8 + (side * 2 - 1) * self.wrong * 10, 5 + fall))
        elif lives == 1 and self.lively and self.app.time % 0.8 < 0.15:
            big = pygame.transform.scale(art.heart(True), (20, 20))
            world.blit(big, (4, 3))
