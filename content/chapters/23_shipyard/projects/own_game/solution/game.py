"""Crate Catcher: steer the boat and catch what the crane drops."""
import random
from enum import Enum, auto

import pygame

TITLE = "Crate Catcher"
SIZE = WIDTH, HEIGHT = 640, 360
WATER = 320
BOAT_SPEED = 320
GOAL = 30


class Screen(Enum):
    TITLE = auto()
    PLAY = auto()
    OVER = auto()


class Crate:
    """A falling crate. Golden ones are rare, fast and worth more."""

    def __init__(self, speed):
        self.golden = random.random() < 0.15
        self.points = 3 if self.golden else 1
        self.color = (250, 205, 80) if self.golden else (170, 110, 60)
        self.speed = speed * (1.4 if self.golden else 1)
        self.y = 40.0
        self.rect = pygame.Rect(random.randint(20, WIDTH - 40), 40, 20, 20)

    def update(self, dt):
        self.y += self.speed * dt
        self.rect.y = round(self.y)


class Game:
    def __init__(self):
        pygame.font.init()
        self.running = True
        self.screen = Screen.TITLE
        self.best = 0
        self.small = pygame.font.Font(None, 28)
        self.large = pygame.font.Font(None, 64)
        self.restart()

    def restart(self):
        self.boat = pygame.Rect(0, 0, 80, 18)
        self.boat.midbottom = (WIDTH // 2, WATER + 6)
        self.x = float(self.boat.x)
        self.crates = []
        self.pause = 0.5
        self.score = 0
        self.lives = 3

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and self.screen is not Screen.PLAY:
            self.restart()
            self.screen = Screen.PLAY

    def update(self, dt):
        if self.screen is not Screen.PLAY:
            return
        keys = pygame.key.get_pressed()
        self.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * BOAT_SPEED * dt
        self.x = max(0.0, min(WIDTH - self.boat.width, self.x))
        self.boat.x = round(self.x)

        self.pause -= dt
        if self.pause <= 0:
            self.crates.append(Crate(110 + self.score * 5))
            self.pause = max(0.45, 1.3 - self.score * 0.03)

        for crate in self.crates[:]:
            crate.update(dt)
            if crate.rect.colliderect(self.boat):
                self.crates.remove(crate)
                self.score += crate.points
            elif crate.rect.top > WATER:
                self.crates.remove(crate)
                self.lives -= 1
        self.best = max(self.best, self.score)
        if self.lives <= 0 or self.score >= GOAL:
            self.screen = Screen.OVER

    def write(self, screen, font, text, center):
        image = font.render(text, True, (240, 240, 250))
        screen.blit(image, image.get_rect(center=center))

    def draw(self, screen):
        screen.fill((90, 160, 220))
        pygame.draw.rect(screen, (70, 70, 90), (0, 24, WIDTH, 8))
        for crate in self.crates:
            pygame.draw.rect(screen, crate.color, crate.rect)
            pygame.draw.rect(screen, (60, 40, 30), crate.rect, 2)
        pygame.draw.rect(screen, (150, 60, 50), self.boat, border_radius=6)
        pygame.draw.rect(screen, (240, 240, 240), (self.boat.centerx - 10, self.boat.y - 16, 26, 16))
        pygame.draw.rect(screen, (30, 70, 130), (0, WATER, WIDTH, HEIGHT - WATER))
        status = f"Score {self.score}   Lives {self.lives}   Best {self.best}"
        self.write(screen, self.small, status, (WIDTH // 2, 12))
        if self.screen is Screen.TITLE:
            self.write(screen, self.large, TITLE, (WIDTH // 2, 120))
            self.write(screen, self.small, f"Left and right: steer. Catch {GOAL} points!", (WIDTH // 2, 180))
            self.write(screen, self.small, "Press Space", (WIDTH // 2, 215))
        elif self.screen is Screen.OVER:
            text = "The harbour thanks you!" if self.score >= GOAL else "Too many crates are swimming"
            self.write(screen, self.large, text, (WIDTH // 2, 130))
            self.write(screen, self.small, "Space: play again", (WIDTH // 2, 190))


def main():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    game = Game()
    while game.running:
        dt = min(clock.tick(60) / 1000, 0.1)
        for event in pygame.event.get():
            game.handle(event)
        game.update(dt)
        game.draw(screen)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
