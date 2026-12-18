"""A box that crosses the window at the same speed, whatever the frame rate."""
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
pygame.display.set_caption("Moving box")
clock = pygame.time.Clock()

SPEED = 200          # pixels per second
x = 0.0
running = True
while running:
    dt = clock.tick(60) / 1000           # seconds since the last frame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    x = (x + SPEED * dt) % screen.get_width()
    screen.fill((24, 20, 37))
    pygame.draw.rect(screen, (255, 204, 92), (x, 160, 40, 40))
    pygame.display.flip()
pygame.quit()