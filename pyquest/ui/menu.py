"""A list of entries to choose from, with the keyboard or the mouse."""

import pygame


class Menu:
    """Keeps the selected row. Entries that cannot be chosen (headings) are skipped."""

    def __init__(self, count: int = 0, blocked=(), selected: int = 0):
        self.count, self.blocked, self.selected = count, set(blocked), selected
        self.rects = {}  # row -> rectangle in canvas pixels, filled in while drawing
        self.settle(1)

    def settle(self, direction: int) -> None:
        if self.count and len(self.blocked) < self.count:
            self.selected %= self.count
            while self.selected in self.blocked:
                self.selected = (self.selected + direction) % self.count

    def handle(self, state, event) -> bool:
        """Moves the selection. Returns True when the selected entry was chosen."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.step(state, -1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.step(state, 1)
            return event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            point = state.app.view.to_world(event.pos)
            for row, rect in self.rects.items():
                if rect.collidepoint(point) and row not in self.blocked:
                    self.selected = row
                    return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        return False

    def step(self, state, direction: int) -> None:
        self.selected += direction
        self.settle(direction)
        state.sound("move")
