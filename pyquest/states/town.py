"""What grows on a map: flags, flowers, lamps, golden signs, more people, the night, and the party."""

import math
import random
from datetime import datetime

import pygame

from pyquest import settings
from pyquest.states.base import HEIGHT, WIDTH

FLOWERS = ((255, 122, 140), (255, 214, 92), (190, 150, 255), (240, 240, 250))
GOLD = (255, 206, 84)
DAY, EVENING, NIGHT = (255, 255, 255), (255, 206, 178), (104, 108, 178)
PARTY = 14  # seconds
# Everybody who may walk around. The more buildings are finished, the more of them come.
WALKERS = {
    "town": (
        "Villager",
        "Woman",
        "OldMan2",
        "Villager4",
        "Princess",
        "Villager2",
        "Monk",
        "OldWoman",
        "Noble",
    ),
    "harbour": ("Villager3", "Hunter", "RobotGreen", "Villager5", "Eskimo", "FighterRed", "OldMan"),
    "island": ("Villager5", "RobotGrey", "Princess", "OldMan3", "Woman", "Samurai"),
}


def daylight(hour: float) -> tuple[int, int, int]:
    """The colour of the light: day from 8 to 17, evening around 18:30, night from 20 to 6."""
    stops = (
        (0, NIGHT),
        (6, NIGHT),
        (7, EVENING),
        (8, DAY),
        (17, DAY),
        (18.5, EVENING),
        (20, NIGHT),
        (24, NIGHT),
    )
    for (start, before), (end, after) in zip(stops, stops[1:], strict=False):
        if hour <= end:
            share = (hour - start) / (end - start)
            return tuple(round(a + (b - a) * share) for a, b in zip(before, after, strict=True))
    return NIGHT


def now() -> float:
    time = datetime.now()
    return time.hour + time.minute / 60


class Town:
    """Draws the additions of one map. The map screen asks for them."""

    def __init__(self, screen):
        self.map, self.app = screen, screen.app
        self.stages, self.party, self.sparks, self.glow = {}, 0.0, [], {}

    def look(self) -> None:
        """Called when the map opens: how far is every building, and is there something to celebrate?"""
        course, save = self.app.course, self.app.save
        self.stages = {c.id: course.stage(c, save) for c in course.on_map(self.map.name)}
        done = sum(stage in ("finished", "mastered") for stage in self.stages.values())
        if done == len(self.stages) and self.map.name not in save["parties"]:
            save["parties"].append(self.map.name)
            self.party = PARTY
            self.map.sound("level")
        self.people(3 + done // 2)

    def people(self, count: int) -> None:
        names = WALKERS[self.map.name][:count]
        doors = [p for p in self.map.map.places if p.kind == "door"]
        for number, name in enumerate(names[len(self.map.walkers) :], len(self.map.walkers)):
            door = doors[number * 3 % len(doors)]
            y = door.y + 18 + number % 2 * 8
            self.map.walkers.append({"name": name, "x": door.x, "y": y, "dir": 1 if number % 2 else -1})

    def done(self, name: str) -> bool:
        return self.stages.get(name) in ("finished", "mastered")

    def lamps(self) -> list[tuple[float, float]]:
        """A street lamp stands next to every finished building."""
        return [(p.x - 24, p.y - 2) for p in self.map.map.places if p.kind == "door" and self.done(p.name)]

    # --- drawing ------------------------------------------------------------------
    def draw_ground(self, world, cx: int, cy: int) -> None:
        """Flowers next to the door, and the lamps."""
        for place in self.map.map.places:
            if place.kind != "door" or not self.done(place.name):
                continue
            x, y = round(place.x - cx), round(place.y - cy)
            for number in range(4 if self.stages[place.name] == "finished" else 9):
                side = -1 if number % 2 else 1
                fx = x + side * (12 + number // 2 * 5)
                fy = y - 4 - number * 7 % 3
                pygame.draw.line(world, (70, 130, 80), (fx, fy), (fx, fy + 3))
                pygame.draw.rect(world, FLOWERS[number % 4], (fx - 1, fy - 1, 3, 2))
        for lx, ly in self.lamps():
            x, y = round(lx - cx), round(ly - cy)
            pygame.draw.rect(world, (54, 50, 70), (x, y - 20, 2, 20))
            pygame.draw.rect(world, (54, 50, 70), (x - 2, y - 25, 6, 6))
            pygame.draw.rect(world, settings.LAMP, (x - 1, y - 24, 4, 4))

    def draw_flag(self, world, x: float, y: float, name: str) -> None:
        """A flag on the roof of a finished building; it is golden when the building is mastered."""
        color = GOLD if self.stages[name] == "mastered" else settings.GOOD
        pygame.draw.line(world, (90, 80, 90), (x, y), (x, y - 16))
        for i in range(12):
            wave = round(math.sin(self.app.time * 5 + i * 0.6 + x) * 1.2)
            pygame.draw.line(world, color, (x + 1 + i, y - 16 + wave), (x + 1 + i, y - 10 + wave))

    def draw_night(self, world, cx: int, cy: int, hour: float | None = None) -> None:
        """Darken the picture, but not around lamps, lit windows and the player."""
        if not self.app.save.options["night"]:
            return
        color = daylight(now() if hour is None else hour)
        if color == DAY:
            return
        dark = pygame.Surface(world.get_size())
        dark.fill(color)
        lights = [(x, y - 20, 46) for x, y in self.lamps()]
        lights += [
            (p.x, p.y - 20, 34) for p in self.map.map.places if p.kind != "picture" and p.kind != "door"
        ]
        lights.append((self.map.x, self.map.y - 8, 40))
        for x, y, size in lights:
            if -size < x - cx < WIDTH + size and -size < y - cy < HEIGHT + size:
                image = self.light(size)
                dark.blit(image, (x - cx - size, y - cy - size), special_flags=pygame.BLEND_RGB_ADD)
        world.blit(dark, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    def light(self, size: int) -> pygame.Surface:
        if size not in self.glow:
            image = self.glow[size] = pygame.Surface((size * 2, size * 2))
            for ring in range(5):  # in hard steps, like the rest of the picture
                level = 24 * (ring + 1)
                pygame.draw.circle(
                    image,
                    (level, round(level * 0.85), round(level * 0.5)),
                    (size, size),
                    size * (5 - ring) // 5,
                )
        return self.glow[size]

    # --- the party ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        self.party = max(0.0, self.party - dt)
        if self.party and random.random() < dt * 2.5:
            x, y, color = random.randint(40, WIDTH - 40), random.randint(30, 120), random.choice(FLOWERS)
            self.sparks += [
                [x, y, random.uniform(-60, 60), random.uniform(-60, 60), 1.0, color] for _ in range(26)
            ]
            self.map.sound("explosion")
        for spark in self.sparks:
            spark[0] += spark[2] * dt
            spark[1] += spark[3] * dt
            spark[4] -= dt
        self.sparks = [spark for spark in self.sparks if spark[4] > 0]

    def draw_party(self, world) -> None:
        for x, y, *_, color in self.sparks:
            pygame.draw.rect(world, color, (x, y, 2, 2))
