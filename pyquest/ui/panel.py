"""Panels: the boxes that menus and messages sit in."""

import pygame

from pyquest import settings


def draw_panel(world: pygame.Surface, rect, fill=settings.PANEL, edge=settings.PANEL_EDGE) -> None:
    """A filled box with a frame one canvas pixel wide and cut corners."""
    rect = pygame.Rect(rect)
    pygame.draw.rect(world, (16, 12, 26), rect.move(0, 1), border_radius=3)
    pygame.draw.rect(world, fill, rect, border_radius=3)
    pygame.draw.rect(world, edge, rect, 1, border_radius=3)


def draw_bar(world: pygame.Surface, rect, share: float, color=settings.ACCENT) -> None:
    """A progress bar; share goes from 0 to 1."""
    rect = pygame.Rect(rect)
    pygame.draw.rect(world, settings.PANEL_DARK, rect, border_radius=2)
    filled = rect.inflate(-2, -2)
    filled.w = round(filled.w * max(0.0, min(1.0, share)))
    if filled.w:
        pygame.draw.rect(world, color, filled, border_radius=1)
    pygame.draw.rect(world, settings.PANEL_EDGE, rect, 1, border_radius=2)
