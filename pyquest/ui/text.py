"""Drawing text."""
import pygame


def draw_text(surface: pygame.Surface, font: pygame.font.Font, text: str, color, **position) -> pygame.Rect:
    """Draw one line of text and return thr rectangle it covers.
    
    position hoes to Surface.get_rect, for example center=(480, 100) or topleft=(20,20).
    """
    image = font.render(text, True, color)
    rect = image.get_rect(**position)
    surface.blit(image, rect)
    return rect