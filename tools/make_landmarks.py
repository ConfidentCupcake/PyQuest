"""Draws the special buildings: some by hand, some from Kenney tiles with details on top.

Run: python -m tools.make_landmarks

The colours are taken from the Kenney tiles, so the landmarks fit between them.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402

from pyquest import settings  # noqa: E402

INK, STONE, LIGHT, SHADE = (63, 38, 49), (139, 155, 180), (192, 203, 220), (90, 105, 136)
RED, DARK_RED, WOOD, SAND = (229, 80, 57), (190, 74, 47), (184, 111, 80), (234, 164, 108)
YELLOW, WATER, NAVY = (254, 206, 96), (99, 199, 240), (38, 43, 68)
GLASS = settings.GLASS  # becomes light as soon as a chapter is finished
DARK_WOOD = (143, 77, 87)
OWN = settings.ASSET_DIR / "own"
T = settings.TILE


def box(image, color, rect, shade=None):
    pygame.draw.rect(image, INK, rect)
    inner = pygame.Rect(rect).inflate(-2, -2)
    pygame.draw.rect(image, color, inner)
    if shade:
        pygame.draw.rect(image, shade, (inner.right - inner.w // 4, inner.y, inner.w // 4, inner.h))


def door(image, x, y):
    box(image, WOOD, (x - 6, y - 14, 12, 14))
    image.set_at((x + 2, y - 7), YELLOW)


def canvas(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


def tile(sheet, number):
    image = pygame.image.load(settings.PACK_DIR / f"tiny_{sheet}" / "tiles.png").convert_alpha()
    columns = image.get_width() // T
    return image.subsurface((number % columns * T, number // columns * T, T, T))


def stamp(image, sheet, rows, x=0, y=0):
    """Put rows of tiles on the picture. None leaves a gap."""
    for dy, row in enumerate(rows):
        for dx, number in enumerate(row):
            if number is not None:
                image.blit(tile(sheet, number), (x + dx * T, y + dy * T))


def window(image, x, y, width=10, height=10):
    box(image, WOOD, (x, y, width, height))
    pygame.draw.rect(image, INK, (x + 2, y + 2, width - 4, height - 4))
    pygame.draw.rect(image, GLASS, (x + 3, y + 3, width - 6, height - 6))
    pygame.draw.line(image, INK, (x + width // 2, y + 3), (x + width // 2, y + height - 4))


def arch(image, color, rect):
    """A round gate with a dark frame that stands on the bottom of rect."""
    rect = pygame.Rect(rect)
    radius = rect.w // 2
    pygame.draw.rect(image, INK, rect, border_top_left_radius=radius, border_top_right_radius=radius)
    inner = pygame.Rect(rect.x + 2, rect.y + 2, rect.w - 4, rect.h - 2)
    pygame.draw.rect(
        image, color, inner, border_top_left_radius=radius - 2, border_top_right_radius=radius - 2
    )
    return inner


def bricks(image, rect):
    """A wall of dark stones with a frame."""
    rect = pygame.Rect(rect)
    old = image.get_clip()
    image.set_clip(rect)
    for y in range(rect.y, rect.bottom, T):
        for x in range(rect.x, rect.right, T):
            image.blit(tile("town", 126), (x, y))
    image.set_clip(old)
    pygame.draw.rect(image, INK, rect, 1)


def battlement(image, rect):
    """The top of a tower or a wall: a light walkway with teeth."""
    x, y, width, height = rect
    count = (width + 2) // 7
    for i in range(count):  # the first tooth is at the left end, the last one at the right end
        box(image, LIGHT, (x + round(i * (width - 5) / (count - 1)), y, 5, 6))
    box(image, LIGHT, (x, y + 4, width, height - 4))
    pygame.draw.line(image, STONE, (x + 1, y + height - 3), (x + width - 2, y + height - 3))
    pygame.draw.line(image, SHADE, (x + 1, y + height - 2), (x + width - 2, y + height - 2))


def slit(image, x, y):
    """A narrow castle window."""
    box(image, LIGHT, (x - 4, y, 8, 11))
    pygame.draw.rect(image, INK, (x - 2, y + 2, 4, 7))
    pygame.draw.rect(image, GLASS, (x - 1, y + 3, 2, 5))


def flag(image, x, y, color=RED):
    pygame.draw.line(image, INK, (x, y), (x, y + 14))
    pygame.draw.polygon(image, INK, [(x, y), (x + 11, y + 4), (x, y + 8)])
    pygame.draw.polygon(image, color, [(x + 1, y + 2), (x + 8, y + 4), (x + 1, y + 6)])


def banner(image, x, y, color=RED):
    pygame.draw.polygon(image, INK, [(x - 5, y), (x + 5, y), (x + 5, y + 14), (x, y + 19), (x - 5, y + 14)])
    pygame.draw.polygon(
        image, color, [(x - 4, y + 1), (x + 4, y + 1), (x + 4, y + 13), (x, y + 17), (x - 4, y + 13)]
    )
    pygame.draw.circle(image, YELLOW, (x, y + 8), 2)


def castle(banners=False):
    image = canvas(80, 80)
    flag(image, 11, 2)
    flag(image, 67, 2)
    bricks(image, (18, 38, 44, 42))
    battlement(image, (16, 30, 48, 14))
    for x in (0, 58):
        bricks(image, (x + 1, 28, 20, 52))
        battlement(image, (x, 16, 22, 15))
        slit(image, x + 11, 38)
    gate = arch(image, WOOD, (29, 51, 22, 29))
    for x in range(gate.x + 4, gate.right - 1, 5):
        pygame.draw.line(image, DARK_WOOD, (x, gate.y + 4), (x, gate.bottom))
    for y in (62, 72):
        pygame.draw.line(image, SHADE, (gate.x, y), (gate.right - 1, y), 2)
    image.set_at((42, 67), YELLOW)
    if banners:
        for x in (11, 69):
            banner(image, x, 53)
    return image


def guildhall():
    return castle(banners=True)


def spytower():
    image = canvas(48, 96)
    bricks(image, (8, 24, 32, 72))
    battlement(image, (4, 13, 40, 17))
    for y in (36, 54):
        slit(image, 24, y)
    arch(image, WOOD, (16, 74, 16, 22))
    pygame.draw.line(image, DARK_WOOD, (24, 78), (24, 95))
    image.set_at((27, 86), YELLOW)
    return image


def barn():
    """The barn from Kenney's Tiny Farm, put together as in the picture of the pack."""
    image = canvas(48, 96)
    pygame.draw.polygon(image, SAND, [(2, 66), (24, 48), (46, 66)])
    stamp(image, "farm", [[None, 82, None], [93, 94, 95], [105, 106, 107], [117, 118, 119]])
    stamp(image, "farm", [[90, 91, 92], [114, 127, 116]], 0, 64)
    stamp(image, "farm", [[129, None, 131]], 0, 64)
    return image


def walls(width, roof, wall):
    """A house from Tiny Town without door and windows: two rows of roof, two rows of wall."""
    r, w, n = {"grey": 0, "red": 4}[roof], {"wood": 0, "stone": 4}[wall], width - 2
    return [
        [48 + r] + [49 + r] * n + [50 + r],
        [60 + r] + [61 + r] * n + [62 + r],
        [72 + w] + [73 + w] * n + [75 + w],
        [72 + w] + [73 + w] * n + [75 + w],
    ]


def chimney(image, x, y, height, color=STONE):
    box(image, color, (x, y + 3, 10, height))
    box(image, LIGHT, (x - 1, y, 12, 5))


def workshop():
    image = canvas(80, 72)
    chimney(image, 58, 0, 16)
    stamp(image, "town", walls(5, "red", "stone"), 0, 8)
    box(image, SHADE, (22, 46, 36, 26))
    pygame.draw.rect(image, NAVY, (25, 51, 30, 21))
    for x in range(24, 56, 6):  # a striped beam above the gate
        pygame.draw.line(image, YELLOW, (x, 49), (x + 3, 47), 2)
    pygame.draw.polygon(image, STONE, [(33, 62), (48, 62), (44, 66), (43, 71), (37, 71), (36, 66)])
    pygame.draw.line(image, LIGHT, (33, 62), (47, 62))
    window(image, 7, 48)
    window(image, 63, 48)
    return image


def factory():
    image = canvas(96, 84)
    for x in (62, 78):
        box(image, STONE, (x, 5, 10, 36))
        box(image, RED, (x, 10, 10, 6))
        box(image, LIGHT, (x - 1, 2, 12, 5))
    stamp(image, "town", [[76, *[77] * 4, 79]] * 3, 0, 36)
    for x in (0, 32, 64):  # a saw-tooth roof with a row of windows
        pygame.draw.polygon(image, INK, [(x, 40), (x, 20), (x + 31, 36), (x + 31, 40)])
        pygame.draw.polygon(image, SHADE, [(x + 6, 38), (x + 6, 25), (x + 29, 37), (x + 29, 38)])
        pygame.draw.rect(image, GLASS, (x + 1, 23, 4, 14))
    pygame.draw.line(image, INK, (0, 40), (95, 40))
    for x in (10, 24, 62, 76):
        window(image, x, 48)
    box(image, SHADE, (36, 56, 24, 28))
    pygame.draw.rect(image, NAVY, (39, 61, 18, 23))
    for x in range(38, 58, 6):
        pygame.draw.line(image, YELLOW, (x, 59), (x + 3, 57), 2)
    return image


def station():
    image = canvas(96, 88)
    stamp(image, "town", walls(6, "red", "wood"), 0, 24)
    box(image, SAND, (34, 14, 28, 74), WOOD)  # the clock tower in the middle
    pygame.draw.polygon(image, INK, [(30, 16), (48, 0), (65, 16)])
    pygame.draw.polygon(image, RED, [(34, 15), (48, 3), (61, 15)])
    pygame.draw.circle(image, INK, (48, 28), 9)
    pygame.draw.circle(image, (250, 240, 220), (48, 28), 7)
    pygame.draw.line(image, INK, (48, 28), (48, 23))
    pygame.draw.line(image, INK, (48, 28), (52, 28))
    for i in range(8):  # a striped awning over the entrance
        pygame.draw.rect(image, (RED, LIGHT)[i % 2], (32 + i * 4, 60, 4, 7))
    pygame.draw.rect(image, INK, (31, 59, 34, 9), 1)
    box(image, WOOD, (41, 68, 14, 20))
    pygame.draw.line(image, INK, (48, 69), (48, 87))
    for x in (7, 20, 66, 79):
        window(image, x, 64)
    return image


def warehouse():
    image = canvas(96, 72)
    stamp(image, "town", walls(6, "grey", "wood"), 0, 8)
    box(image, SAND, (26, 40, 44, 32))
    for x in (28, 48):  # two big sliding doors
        box(image, WOOD, (x, 43, 20, 29))
        pygame.draw.line(image, SAND, (x + 2, 45), (x + 17, 70), 2)
        pygame.draw.line(image, SAND, (x + 17, 45), (x + 2, 70), 2)
        pygame.draw.rect(image, SAND, (x + 1, 44, 18, 27), 1)
    window(image, 9, 48)
    window(image, 77, 48)
    return image


def shipyard():
    image = canvas(96, 80)
    pygame.draw.ellipse(image, INK, (0, 0, 96, 84))
    pygame.draw.ellipse(image, SHADE, (1, 1, 94, 82))
    for x in range(12, 90, 12):  # the ribs of the round roof
        pygame.draw.line(image, STONE, (x, 4), (x, 40))
    mask = canvas(96, 80)
    pygame.draw.ellipse(mask, (255, 255, 255), (1, 1, 94, 82))
    image.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    pygame.draw.ellipse(image, INK, (0, 0, 96, 84), 2)
    stamp(image, "town", [[72, *[73] * 4, 75]] * 2, 0, 48)
    pygame.draw.line(image, INK, (0, 47), (95, 47))
    inner = arch(image, NAVY, (22, 28, 52, 52))
    pygame.draw.polygon(image, INK, [(31, 50), (64, 50), (48, 78)])  # the bow of a new ship
    pygame.draw.polygon(image, RED, [(34, 52), (61, 52), (48, 75)])
    pygame.draw.polygon(image, DARK_RED, [(48, 52), (61, 52), (48, 75)])
    pygame.draw.line(image, LIGHT, (33, 51), (62, 51), 2)
    pygame.draw.line(image, WOOD, (48, 34), (48, 49), 2)
    pygame.draw.line(image, SAND, (inner.x, 79), (inner.right - 1, 79), 2)
    window(image, 6, 58)
    window(image, 80, 58)
    return image


def lighthouse():
    image = pygame.Surface((48, 96), pygame.SRCALPHA)
    for y in range(26, 90):  # the tower gets wider towards the ground, without steps
        half, red = 9 + (y - 26) * 7 // 64, (y - 26) // 13 % 2 == 0
        pygame.draw.line(image, RED if red else LIGHT, (24 - half, y), (23 + half, y))
        pygame.draw.line(image, DARK_RED if red else STONE, (24 + half // 2, y), (23 + half, y))
        image.set_at((23 - half, y), INK)
        image.set_at((24 + half, y), INK)
    box(image, GLASS, (15, 12, 18, 15))
    pygame.draw.line(image, INK, (24, 12), (24, 26))
    pygame.draw.polygon(image, INK, [(12, 13), (24, 1), (36, 13)])
    pygame.draw.polygon(image, RED, [(15, 12), (24, 3), (33, 12)])
    box(image, STONE, (11, 25, 26, 4))
    box(image, SHADE, (6, 88, 36, 8))
    door(image, 24, 92)
    return image


def observatory():
    image = pygame.Surface((80, 64), pygame.SRCALPHA)
    pygame.draw.circle(image, INK, (40, 30), 25)
    pygame.draw.circle(image, LIGHT, (40, 30), 24)
    pygame.draw.circle(image, STONE, (45, 32), 19)
    pygame.draw.circle(image, LIGHT, (39, 31), 19)
    pygame.draw.polygon(image, NAVY, [(40, 30), (52, 6), (60, 13)])
    pygame.draw.line(image, INK, (43, 24), (63, 3), 6)
    pygame.draw.line(image, YELLOW, (43, 24), (62, 4), 3)
    box(image, SHADE, (8, 30, 64, 34))
    for x in range(10, 70, 8):
        pygame.draw.line(image, STONE, (x, 40), (x + 4, 40))
        pygame.draw.line(image, STONE, (x - 1, 54), (x + 3, 54))
    for x in (16, 54):
        box(image, GLASS, (x, 42, 10, 9))
    door(image, 40, 63)
    return image


def clocktower():
    image = pygame.Surface((48, 96), pygame.SRCALPHA)
    pygame.draw.polygon(image, INK, [(6, 25), (24, 0), (42, 25)])
    pygame.draw.polygon(image, SHADE, [(9, 24), (24, 3), (39, 24)])
    box(image, WOOD, (9, 24, 30, 72), DARK_RED)
    for y in range(58, 80, 7):
        for x in range(12 + y % 2 * 4, 34, 9):
            pygame.draw.line(image, SAND, (x, y), (x + 4, y))
    pygame.draw.circle(image, INK, (24, 41), 13)
    pygame.draw.circle(image, (250, 240, 220), (24, 41), 11)
    for dx, dy in ((0, -9), (9, 0), (0, 9), (-9, 0)):
        image.set_at((24 + dx, 41 + dy), INK)
    pygame.draw.line(image, INK, (24, 41), (24, 34), 2)
    pygame.draw.line(image, INK, (24, 41), (30, 41), 2)
    door(image, 24, 95)
    return image


def maze():
    """A garden of high hedges with a gate; you look at it from above."""
    image, hedge, leaf = canvas(80, 72), (54, 104, 70), (92, 152, 92)
    pygame.draw.rect(image, INK, (0, 4, 80, 68), border_radius=3)
    pygame.draw.rect(image, SAND, (2, 6, 76, 64))
    walls = [(2, 6, 76, 7), (2, 6, 7, 64), (71, 6, 7, 64), (2, 62, 29, 8), (49, 62, 29, 8)]
    walls += [
        (16, 20, 32, 6),
        (16, 20, 6, 28),
        (55, 13, 6, 28),
        (28, 34, 26, 6),
        (28, 34, 6, 28),
        (42, 48, 22, 6),
    ]
    for rect in walls:
        pygame.draw.rect(image, hedge, rect)
        pygame.draw.rect(image, leaf, (rect[0], rect[1], rect[2], 3))
    for x, y in ((12, 8), (40, 9), (66, 20), (18, 40), (30, 50), (58, 50), (8, 58)):
        pygame.draw.rect(image, (240, 140, 160), (x, y, 2, 2))
    for x in (30, 45):
        box(image, STONE, (x, 52, 6, 20))
        box(image, LIGHT, (x - 1, 49, 8, 5))
    pygame.draw.rect(image, GLASS, (32, 56, 2, 5))
    pygame.draw.rect(image, GLASS, (47, 56, 2, 5))
    return image


def glassworks():
    """A house made of windows."""
    image = canvas(80, 72)
    pygame.draw.polygon(image, INK, [(0, 30), (40, 0), (79, 30)])
    pygame.draw.polygon(image, LIGHT, [(4, 29), (40, 2), (75, 29)])
    for x, top in ((14, 24), (27, 14), (42, 9), (53, 14), (66, 24)):
        pygame.draw.polygon(image, INK, [(x - 6, 28), (x - 6, top), (x + 6, top), (x + 6, 28)])
        pygame.draw.rect(image, GLASS, (x - 5, top + 1, 10, 27 - top))
    box(image, STONE, (2, 29, 76, 43))
    for row in range(2):
        for column in range(5):
            if row and column == 2:
                continue
            box(image, WOOD, (6 + column * 14, 33 + row * 18, 12, 15))
            pygame.draw.rect(image, GLASS, (8 + column * 14, 35 + row * 18, 8, 11))
            pygame.draw.line(
                image, WOOD, (12 + column * 14, 35 + row * 18), (12 + column * 14, 45 + row * 18)
            )
    door(image, 40, 71)
    return image


def radio():
    """The radio house: its mast sends pages into the world."""
    image = canvas(80, 96)
    for y in range(6, 44, 6):  # the mast
        wide = 3 + (y - 6) // 6
        pygame.draw.line(image, INK, (40 - wide, y), (40 + wide, y))
        pygame.draw.line(image, RED if y % 12 else LIGHT, (40 - wide, y), (40 + wide, y + 6), 2)
    pygame.draw.line(image, INK, (40, 0), (31, 46))
    pygame.draw.line(image, INK, (40, 0), (49, 46))
    pygame.draw.circle(image, YELLOW, (40, 3), 3)
    for size in (9, 15):
        pygame.draw.arc(image, WATER, (40 - size, 4 - size, size * 2, size * 2), -0.8, 0.8, 2)
        pygame.draw.arc(image, WATER, (40 - size, 4 - size, size * 2, size * 2), 2.34, 3.94, 2)
    stamp(image, "town", walls(5, "grey", "stone")[1:], 0, 48)
    window(image, 7, 72)
    window(image, 63, 72)
    window(image, 21, 72)
    window(image, 49, 72)
    door(image, 40, 95)
    return image


def old_house():
    """Mira's house: old, crooked and full of ivy."""
    image, ivy = canvas(80, 80), (70, 128, 80)
    chimney(image, 56, 4, 20, WOOD)
    pygame.draw.polygon(image, INK, [(2, 40), (30, 8), (54, 12), (78, 42)])
    pygame.draw.polygon(image, DARK_WOOD, [(6, 39), (31, 10), (53, 14), (74, 40)])
    for y in range(18, 40, 6):
        pygame.draw.line(image, INK, (30 - (y - 8), y), (54 + (y - 14), y))
    pygame.draw.rect(image, INK, (8, 40, 64, 40))
    pygame.draw.rect(image, SAND, (10, 41, 60, 38))
    for x in (10, 38, 67):
        pygame.draw.rect(image, WOOD, (x, 41, 3, 38))
    pygame.draw.line(image, WOOD, (13, 60), (37, 42), 3)
    window(image, 17, 52, 12, 12)
    window(image, 53, 52, 12, 12)
    window(image, 34, 24, 10, 10)
    door(image, 42, 79)
    for x, height in ((10, 30), (13, 22), (16, 12), (68, 26), (65, 14)):
        for y in range(78 - height, 79, 3):
            pygame.draw.rect(image, ivy, (x + y % 2, y, 3, 2))
            pygame.draw.rect(image, (110, 170, 100), (x + 1 - y % 2, y, 1, 1))
    return image


def fair():
    image = pygame.Surface((80, 64), pygame.SRCALPHA)
    pygame.draw.polygon(image, INK, [(3, 34), (40, 2), (77, 34)])
    colors = (RED, LIGHT)
    for i in range(8):
        pygame.draw.polygon(image, colors[i % 2], [(40, 5), (7 + i * 8, 32), (15 + i * 8, 32)])
    for i in range(8):
        box(image, colors[(i + 1) % 2], (6 + i * 8 + (i > 3), 33, 9, 30))
    pygame.draw.polygon(image, NAVY, [(40, 34), (30, 63), (50, 63)])
    pygame.draw.line(image, INK, (40, 5), (40, 0))
    pygame.draw.polygon(image, YELLOW, [(40, 0), (50, 2), (40, 5)])
    return image


LETTERS = {  # the sign of the arcade
    "P": ("###.", "#..#", "###.", "#...", "#..."),
    "L": ("#...", "#...", "#...", "#...", "####"),
    "A": (".##.", "#..#", "####", "#..#", "#..#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#.."),
}


def arcade():
    image, violet, dark = canvas(80, 72), (122, 88, 160), (92, 66, 128)
    box(image, violet, (2, 24, 76, 48), dark)
    box(image, LIGHT, (0, 20, 80, 6))
    for x in range(4, 78, 6):  # a row of bulbs
        pygame.draw.rect(image, (YELLOW, RED)[x // 6 % 2], (x, 22, 2, 2))
    box(image, NAVY, (13, 0, 54, 20))
    pygame.draw.rect(image, YELLOW, (14, 1, 52, 18), 1)
    x = 18
    for letter in "PLAY":
        for row, line in enumerate(LETTERS[letter]):
            for column, pixel in enumerate(line):
                if pixel == "#":
                    pygame.draw.rect(image, YELLOW, (x + column * 2, 5 + row * 2, 2, 2))
        x += len(LETTERS[letter][0]) * 2 + 4
    for left, color in ((7, WATER), (57, (120, 214, 130))):  # a machine behind each window
        box(image, NAVY, (left, 34, 16, 24))
        box(image, color, (left + 4, 38, 8, 7))
        pygame.draw.rect(image, SHADE, (left + 4, 46, 8, 11))
        pygame.draw.rect(image, RED, (left + 6, 48, 2, 2))
        pygame.draw.rect(image, YELLOW, (left + 9, 48, 1, 2))
    box(image, WOOD, (28, 40, 24, 32))
    for left in (30, 41):
        pygame.draw.rect(image, INK, (left, 43, 9, 29))
        pygame.draw.rect(image, GLASS, (left + 1, 44, 7, 27))
        pygame.draw.line(image, LIGHT, (left + 2, 52), (left + 6, 46))
    pygame.draw.rect(image, YELLOW, (38, 57, 1, 5))
    pygame.draw.rect(image, YELLOW, (41, 57, 1, 5))
    return image


def plot():
    image = pygame.Surface((80, 48), pygame.SRCALPHA)
    pygame.draw.rect(image, INK, (0, 6, 80, 42), border_radius=4)
    pygame.draw.rect(image, SAND, (1, 7, 78, 40), border_radius=4)
    for x, y in ((12, 38), (60, 20), (36, 32), (70, 40), (20, 18)):
        pygame.draw.rect(image, WOOD, (x, y, 3, 1))
    for x in (10, 34, 58):
        box(image, WOOD, (x, 0, 4, 24))
    box(image, WOOD, (6, 8, 62, 4))
    box(image, YELLOW, (44, 24, 26, 12))
    for x in (47, 53, 59, 65):
        pygame.draw.line(image, INK, (x, 33), (x + 3, 26))
    return image


def pier():
    image = pygame.Surface((48, 80), pygame.SRCALPHA)
    for y in range(0, 80, 5):
        box(image, WOOD, (0, y, 48, 6))
        pygame.draw.line(image, SAND, (2, y + 1), (45, y + 1))
    for y in (8, 40, 72):
        for x in (0, 43):
            box(image, SHADE, (x, y, 5, 8))
    return image


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    OWN.mkdir(parents=True, exist_ok=True)
    drawn = (lighthouse, observatory, clocktower, fair, plot, pier, castle, guildhall, spytower, barn)
    drawn += (workshop, factory, station, warehouse, shipyard, arcade, maze, glassworks, radio, old_house)
    for picture in drawn:
        pygame.image.save(picture(), OWN / f"{picture.__name__}.png")
    ninja = settings.PACK_DIR / "ninja" / "ui"
    pygame.image.save(pygame.image.load(ninja / "Boat.png"), OWN / "ferry.png")
    pygame.image.save(pygame.image.load(ninja / "Crane.png"), OWN / "crane.png")
    print("Landmarks written to", OWN)


if __name__ == "__main__":
    main()
