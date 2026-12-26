"""Pictures: tiles, sprites, bosses and the backdrops of each chapter."""

import math

import pygame

from pyquest import settings

T = settings.TILE
PACKS = settings.PACK_DIR
FACING = {"down": 0, "up": 1, "left": 2, "right": 3}  # the columns of a character sheet
BOSS_FRAMES = {
    "GiantRedSamurai": 96,
    "GiantBlueSamurai": 96,
    "GiantSlime": 62,
    "GiantSlime2": 62,
    "SquidGreen": 76,
    "SquidRed": 76,
    "TenguRed": 82,
    "TenguBlue": 68,
}  # others are square

# Things that are two tiles high: the upper tile and the lower tile that belongs to it.
TALL = {
    ("town", 3): 15,  # tall trees
    ("town", 4): 16,
    ("town", 92): 104,  # a well
    ("farm", 3): 15,  # a fir tree
    ("ski", 6): 18,
    ("factory", 72): 84,  # a filing cabinet
    ("factory", 73): 85,  # two stacked boxes
    ("dungeon", 63): 75,  # a bookcase
}

# A backdrop: sky colour or wall tile, ground tiles, and decorations as (sheet, tile, x, y) in tiles.
# y counts from the ground upwards: 0 stands on the floor. Tall things are named by their upper tile.
BACKDROPS = {
    "town": {
        "sky": (126, 178, 224),
        "ground": ("town", 0),
        "top": ("town", 1),
        "decor": [
            ("town", 4, 0, 0),
            ("town", 5, 1, 0),
            ("town", 28, 27, 0),
            ("town", 4, 28, 0),
            ("town", 29, 25, 0),
            ("town", 17, 2, 0),
        ],
        "hills": (100, 160, 120),
    },
    "farm": {
        "sky": (246, 196, 134),
        "ground": ("town", 25),
        "top": ("town", 25),
        "decor": [
            ("farm", 11, 0, 0),
            ("farm", 23, 1, 0),
            ("farm", 47, 28, 0),
            ("farm", 35, 27, 0),
            ("farm", 83, 3, 0),
            ("farm", 120, 25, 0),
        ],
        "hills": (190, 140, 96),
    },
    "factory": {
        "sky": (66, 58, 78),
        "ground": ("factory", 0),
        "top": ("factory", 0),
        "wall": ("factory", 3),
        "decor": [
            ("factory", 72, 0, 0),
            ("factory", 72, 1, 0),
            ("factory", 73, 28, 0),
            ("factory", 98, 27, 0),
            ("factory", 121, 3, 0),
            ("factory", 126, 25, 0),
        ],
    },
    "dungeon": {
        "sky": (48, 52, 74),
        "ground": ("dungeon", 48),
        "top": ("dungeon", 49),
        "wall": ("dungeon", 40),
        "decor": [
            ("dungeon", 89, 0, 0),
            ("dungeon", 82, 1, 0),
            ("dungeon", 63, 28, 0),
            ("dungeon", 72, 27, 0),
            ("dungeon", 29, 5, 4),
            ("dungeon", 29, 24, 4),
        ],
    },
    "library": {
        "sky": (70, 46, 50),
        "ground": ("dungeon", 48),
        "top": ("dungeon", 48),
        "wall": ("dungeon", 0),
        "decor": [
            ("dungeon", 63, 0, 0),
            ("dungeon", 63, 1, 0),
            ("dungeon", 63, 2, 0),
            ("dungeon", 63, 28, 0),
            ("dungeon", 63, 27, 0),
            ("dungeon", 72, 25, 0),
        ],
    },
    "night": {
        "sky": (20, 22, 52),
        "ground": ("town", 0),
        "top": ("town", 1),
        "stars": True,
        "dark": (96, 104, 170),
        "decor": [("town", 4, 0, 0), ("town", 28, 28, 0), ("town", 83, 26, 0)],
        "hills": (36, 40, 78),
    },
    "castle": {
        "sky": (150, 168, 200),
        "ground": ("town", 109),
        "top": ("town", 97),
        "wall": ("town", 126),
        "paved": True,
        "decor": [("town", 125, 5, 3), ("town", 125, 24, 3), ("town", 107, 0, 0), ("town", 95, 28, 0)],
    },
    "harbour": {
        "sky": (246, 170, 130),
        "ground": ("battle", 37),
        "top": ("battle", 37),
        "sea": True,
        "decor": [("battle", 139, 1, 0), ("battle", 157, 27, 0), ("battle", 175, 24, 0)],
        "hills": (150, 110, 150),
    },
    "ski": {
        "sky": (150, 204, 240),
        "ground": ("ski", 0),
        "top": ("ski", 5),
        "decor": [("ski", 6, 0, 0), ("ski", 30, 1, 0), ("ski", 6, 28, 0), ("ski", 69, 26, 0)],
        "hills": (206, 226, 244),
    },
}


class Art:
    """Loads each picture once. It lives exactly as long as the App's window."""

    def __init__(self):
        self.sheets, self.cache = {}, {}

    def image(self, path) -> pygame.Surface:
        if path not in self.cache:
            self.cache[path] = pygame.image.load(path).convert_alpha()
        return self.cache[path]

    def tile(self, sheet: str, number: int) -> pygame.Surface:
        """One 16 x 16 tile of a Kenney pack, for example tile("town", 5)."""
        key = (sheet, number)
        if key not in self.cache:
            image = self.image(PACKS / f"tiny_{sheet}" / "tiles.png")
            columns = image.get_width() // T
            self.cache[key] = image.subsurface((number % columns * T, number // columns * T, T, T))
        return self.cache[key]

    def icon(self, name: str) -> pygame.Surface:
        """An icon named "town:117" (a tile) or "Book" (an item of the ninja pack)."""
        if ":" in name:
            sheet, number = name.split(":")
            return self.tile(sheet, int(number))
        return self.image(PACKS / "ninja" / "items" / f"{name}.png")

    def character(self, name: str, facing: str = "down", step: float = 0) -> pygame.Surface:
        """One frame of a walking character. step 0 is standing still."""
        sheet = self.image(PACKS / "ninja" / "characters" / f"{name}.png")
        rows = max(1, min(4, sheet.get_height() // T))
        return sheet.subsurface((FACING[facing] * T, int(step) % rows * T, T, T))

    def monster(self, name: str, step: float = 0) -> pygame.Surface:
        sheet = self.image(PACKS / "ninja" / "monsters" / f"{name}.png")
        return sheet.subsurface((0, int(step) % 4 * T, T, T))

    def boss(self, name: str, step: float = 0, hit: bool = False) -> pygame.Surface:
        path = PACKS / "ninja" / "bosses" / f"{name}{'_hit' if hit else ''}.png"
        if hit and not path.exists():
            path = PACKS / "ninja" / "bosses" / f"{name}.png"
        sheet = self.image(path)
        width = BOSS_FRAMES.get(name, sheet.get_height())
        return sheet.subsurface(
            (int(step) % (sheet.get_width() // width) * width, 0, width, sheet.get_height())
        )

    def heart(self, full: bool) -> pygame.Surface:
        return self.image(PACKS / "ninja" / "ui" / "Heart.png").subsurface((64 if full else 0, 0, T, T))

    def explosion(self, share: float) -> pygame.Surface:
        sheet = self.image(PACKS / "ninja" / "fx" / "explosion.png")
        return sheet.subsurface((min(8, int(share * 9)) * 40, 0, 40, 40))

    def landmark(self, name: str, lit: bool = False) -> pygame.Surface:
        """A building that is one picture. lit: there is light behind its windows."""
        image = self.image(settings.ASSET_DIR / "own" / f"{name}.png")
        if not lit:
            return image
        key = ("lit", name)
        if key not in self.cache:
            pixels = pygame.PixelArray(image.copy())
            pixels.replace(settings.GLASS, settings.LAMP)
            self.cache[key] = pixels.make_surface()
            pixels.close()
        return self.cache[key]

    def stand(self, surface: pygame.Surface, sheet: str, number: int, x: float, bottom: float) -> None:
        """Draw a tile that stands on the ground. Tall things such as trees consist of two tiles."""
        lower = TALL.get((sheet, number))
        if lower is not None:
            surface.blit(self.tile(sheet, lower), (x, bottom - T))
            bottom -= T
        surface.blit(self.tile(sheet, number), (x, bottom - T))

    def backdrop(self, name: str, ground_rows: int = 3) -> pygame.Surface:
        """The scene behind a chapter's lessons and games, painted once."""
        key = ("backdrop", name, ground_rows)
        if key in self.cache:
            return self.cache[key]
        spec, (width, height) = BACKDROPS[name], settings.WORLD_SIZE
        image = pygame.Surface((width, height))
        image.fill(spec["sky"])
        floor = height - ground_rows * T
        for y in range(0, floor, 6):  # a soft change of colour towards the horizon, in hard steps
            light = 1.0 + 0.18 * (y // 24 * 24) / floor
            image.fill([min(255, int(c * light)) for c in spec["sky"]], (0, y, width, 6))
        if spec.get("stars"):
            for i in range(70):
                image.set_at(
                    (i * 197 % width, i * i * 31 % floor), (230, 230, 250) if i % 3 else (140, 150, 210)
                )
        if "wall" in spec:
            wall = self.tile(*spec["wall"]).copy()
            wall.fill((150, 150, 165), special_flags=pygame.BLEND_RGB_MULT)
            for x in range(0, width, T):
                for y in range(floor - 15 * T, floor, T):
                    image.blit(wall, (x, y))
        if "hills" in spec:
            for x in range(width):
                top = floor - 26 - int(14 * math.sin(x / 47) + 9 * math.sin(x / 19 + 1))
                pygame.draw.line(image, spec["hills"], (x, top), (x, floor))
        for x in range(0, width, T):
            for row in range(ground_rows):
                image.blit(
                    self.tile(
                        *spec["top" if row == 0 and (spec.get("paved") or x // T % 3 == 0) else "ground"]
                    ),
                    (x, floor + row * T),
                )
        for sheet, number, x, y in spec["decor"]:
            if y and "wall" in spec:  # a part of the wall, so it is as dark as the wall
                piece = self.tile(sheet, number).copy()
                piece.fill((150, 150, 165), special_flags=pygame.BLEND_RGB_MULT)
                image.blit(piece, (x * T, floor - (y + 1) * T))
            else:
                self.stand(image, sheet, number, x * T + 8, floor - y * T + (4 if "sea" in spec else 2))
        if "dark" in spec:
            image.fill(spec["dark"], (0, floor, width, height), special_flags=pygame.BLEND_RGB_MULT)
        self.cache[key] = image
        return image
