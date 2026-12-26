import os
import random
import re

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame  # noqa: E402
from pq import eq, load, need, ok, source  # noqa: E402

KEYS = [
    pygame.K_SPACE,
    pygame.K_RETURN,
    pygame.K_LEFT,
    pygame.K_RIGHT,
    pygame.K_UP,
    pygame.K_DOWN,
    pygame.K_a,
    pygame.K_d,
    pygame.K_w,
    pygame.K_s,
    pygame.K_1,
    pygame.K_x,
]


def new_game():
    pygame.init()
    module = load("game")
    screen = pygame.display.set_mode(need(module, "SIZE"))
    return need(module, "Game")(), screen


def test_title():
    "The game has its own name | Das Spiel hat einen eigenen Namen"
    title = need(load("game"), "TITLE")
    ok(
        isinstance(title, str) and title.strip() and title != "My game",
        "Give your game its own TITLE.",
        "Gib deinem Spiel einen eigenen TITLE.",
    )


def test_frames():
    "60 frames without a window | 60 Bilder ohne Fenster"
    game, screen = new_game()
    ok(game.running, "After the start, running must be True.", "Nach dem Start muss running True sein.")
    for _ in range(60):
        game.update(1 / 60)
        game.draw(screen)
    colors = {
        tuple(screen.get_at((x, y)))
        for x in range(0, screen.get_width(), 4)
        for y in range(0, screen.get_height(), 4)
    }
    ok(
        len(colors) > 2,
        "There is almost nothing to see on the screen yet.",
        "Auf dem Bildschirm ist noch fast nichts zu sehen.",
    )


def test_keys():
    "Survives wild key presses | Übersteht wilde Tastendrücke"
    game, screen = new_game()
    dice = random.Random(1)
    seen = set()
    for number in range(1200):
        if number % 7 == 0:
            key = dice.choice(KEYS)
            for kind in (pygame.KEYDOWN, pygame.KEYUP):
                game.handle(pygame.event.Event(kind, key=key, mod=0, unicode="", scancode=0))
        game.update(1 / 30)
        if number % 20 == 0:
            game.draw(screen)
            seen.add(pygame.image.tobytes(screen, "RGB"))
    ok(
        len(seen) > 5,
        "The picture hardly changes, whatever is pressed.",
        "Das Bild ändert sich kaum, egal was gedrückt wird.",
    )


def test_quit():
    "Closes cleanly | Lässt sich sauber schließen"
    game, _ = new_game()
    game.handle(pygame.event.Event(pygame.QUIT))
    eq(game.running, False, "running after QUIT / running nach QUIT")


def test_readme():
    "The checklist is ticked | Die Checkliste ist abgehakt"
    text = source("README.md")
    done, open_points = len(re.findall(r"\[[xX]\]", text)), len(re.findall(r"\[ \]", text))
    ok(
        not open_points,
        f"{open_points} points of the checklist are still open.",
        f"{open_points} Punkte der Checkliste sind noch offen.",
    )
    ok(done >= 4, "The checklist needs its four points.", "Die Checkliste braucht ihre vier Punkte.")
    ok(
        "What is it about?" not in text,
        "Describe your game in the README.",
        "Beschreib dein Spiel in der README.",
    )
