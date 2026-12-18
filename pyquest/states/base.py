"""The base class of every screen."""
import pygame

# Both Enter keys: the main one and the one on the number pad
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)

class State: 
    """One screen of the game: the title, the map, a lesson, a drill.
    
    The App keeps the screens on a stack. Only the top one gets events, updates and draws.
    """
    
    def __init__(self, app):
        self.app = app
        
        def handle(self, event: pygame.event.Event) -> None:
            """React to one event, such as a key press. Called before update()."""
            
        def update(self, dt: float) -> None:
            """Move things on. dt is the time since the last frame, in seconds."""
            
        def draw(self, screen: pygame.Surface) -> None:
            """Draw the whole screen."""