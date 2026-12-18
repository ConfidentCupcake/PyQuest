"""The window, the main loop and the stack of screens."""
import pygame

from pyquest import settings


class App:
    """Owns the window and runs the main loop. The loop state on the stack is the active screen,"""
    
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.screen = pygame.display.set_mode(settings.WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.states = []
        self.running = False
        
    # --- the stack -------------------------------------------------------------------- #
    def push(self, state) -> None:
        """Show a new screen on top. The one below waits until it is on top again."""
        self.states.append(state)
        
    def pop(self) -> None:
        """Close the top screen. Closing the last one ends the game."""
        self.states.pop()
        if not self.states:
            self.running = False
            
    def quit(self) -> None:
        """Ends the app"""
        self.running = False
        
    # --- the loop --------------------------------------------------------------------- #
    def frame(self, events: list, dt: float) -> None:
        """One frame: event, update, draw. run() calls it; tests calls it directly."""
        dt = min(dt, settings.MAX_FRAME_TIME)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif self.states:
                self.states[-1].handle(event)
        if self.states:
            self.states[-1].update(dt)
            self.states[-1].draw(self.screen)
            
    
    def run(self, first_state) -> None:
        """Show first_state and loop until the game ends, then close the window."""
        self.push(first_state)
        self.running = True
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000
            self.frame(pygame.event.get(), dt)
            pygame.display.flip()
        pygame.quit()