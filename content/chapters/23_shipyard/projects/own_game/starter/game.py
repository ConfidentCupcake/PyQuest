import pygame

TITLE = "My game"
SIZE = (640, 360)


class Game:
    def __init__(self):
        self.running = True

    def handle(self, event):
        """React to one event."""

    def update(self, dt):
        """Move everything. dt is the time since the last frame in seconds."""

    def draw(self, screen):
        """Draw everything."""
        screen.fill((20, 30, 60))


def main():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    game = Game()
    while game.running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            game.handle(event)
        game.update(dt)
        game.draw(screen)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
