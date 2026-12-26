"""Drawing text on the pixel canvas and on the sharp text layer."""

import pygame


def draw_text(
    surface: pygame.Surface, font: pygame.font.Font, text: str, color, antialias: bool = True, **position
) -> pygame.Rect:
    """Draw one line of text and return the rectangle it covers.

    position goes to Surface.get_rect, for example center=(480, 100) or topleft=(20, 20).
    """
    image = font.render(text, antialias, color)
    rect = image.get_rect(**position)
    surface.blit(image, rect)
    return rect


def pixel_logo(world: pygame.Surface, fonts, text: str, size: int, color, **position) -> pygame.Rect:
    """The name of the game in the pixel font, with a hard shadow. Everything else uses sharp text."""
    font = fonts.pixel(size)
    rect = font.render(text, False, color).get_rect(**position)
    world.blit(font.render(text, False, (20, 16, 30)), rect.move(0, size // 16))
    world.blit(font.render(text, False, color), rect)
    return rect


def screen_text(
    screen: pygame.Surface, view, fonts, text: str, size: float, color, **position
) -> pygame.Rect:
    """Sharp text on the window. size and position are given in canvas pixels, like everything else."""
    position = {name: view.to_screen(point) for name, point in position.items()}
    return draw_text(screen, fonts.text(size * view.scale), text, color, **position)


def screen_heading(
    screen: pygame.Surface, view, fonts, text: str, size: float, color, **position
) -> pygame.Rect:
    """A bold heading on the window, with a small shadow so that it is readable on any scenery."""
    font = fonts.bold(size * view.scale)
    position = {name: view.to_screen(point) for name, point in position.items()}
    shadow = {name: (x, y + view.scale) for name, (x, y) in position.items()}
    draw_text(screen, font, text, (20, 16, 30), **shadow)
    return draw_text(screen, font, text, color, **position)
