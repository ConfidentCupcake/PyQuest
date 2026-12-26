"""Builds the first version of the three maps as Tiled files. Run: python -m tools.make_maps

You can open the results in Tiled (https://www.mapeditor.org) and change them by hand. After that,
do not run this tool again, because it writes the files from scratch.
"""

import json
import random

from pyquest import settings
from pyquest.art import TALL

T = settings.TILE
SHEETS = {"town": 132, "farm": 132, "factory": 132, "dungeon": 132, "battle": 198, "ski": 132}
FIRST, _next = {}, 1
for _name, _count in SHEETS.items():
    FIRST[_name] = _next
    _next += _count


def house(width: int, roof: str, wall: str, chimney: bool = True, windows: bool = True) -> list[list[str]]:
    """A Tiny Town house: two rows of roof and two rows of wall with a door in the middle."""
    r = 0 if roof == "grey" else 4
    w = 0 if wall == "wood" else 4
    middle = width // 2
    top = [48 + r] + [49 + r] * (width - 2) + [50 + r]
    low = [60 + r] + [61 + r] * (width - 2) + [62 + r]
    if chimney:
        top[1] = 51 + r
    low[middle] = 63 + r
    upper = [72 + w] + [73 + w] * (width - 2) + [75 + w]
    lower = upper[:]
    if windows:
        upper[1] = upper[width - 2] = 84 + w
    lower[middle] = 85 + w
    return [[f"town:{n}" for n in row] for row in (top, low, upper, lower)]


class Map:
    def __init__(self, width: int, height: int, seed: int):
        self.width, self.height = width, height
        self.ground = [["town:0"] * width for _ in range(height)]
        self.things = [[""] * width for _ in range(height)]
        self.solid = [[0] * width for _ in range(height)]
        self.road, self.places, self.dice = set(), [], random.Random(seed)

    def add_road(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self.road |= {(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)}

    def place(self, name: str, kind: str, x: float, y: float, area=(0, 0, 0, 0), image: str = "") -> None:
        self.places.append({"name": name, "type": kind, "x": x, "y": y, "area": area, "image": image})

    def building(self, name: str, x: int, bottom: int, stamp: list[list[str]]) -> None:
        """Put a building with its door in the middle; bottom is the row of the door."""
        top = bottom - len(stamp) + 1
        for dy, row in enumerate(stamp):
            for dx, tile in enumerate(row):
                self.things[top + dy][x + dx] = tile
                self.solid[top + dy][x + dx] = int(bool(tile))
        width = len(stamp[0])
        self.place(
            name,
            "door",
            (x + width // 2) * T + 8,
            (bottom + 1) * T + 6,
            (x * T, top * T, width * T, len(stamp) * T),
        )
        self.path_to(x + width // 2, bottom)

    def landmark(
        self,
        name: str,
        kind: str,
        x: int,
        bottom: int,
        image: str,
        size: tuple[int, int],
        solid_rows: int = 2,
    ) -> None:
        width, height = size
        columns = width // T
        for dy in range(solid_rows):
            for dx in range(columns):
                self.solid[bottom - dy][x + dx] = 1
        self.place(
            name,
            kind,
            x * T + width / 2,
            (bottom + 1) * T + 6,
            (x * T, (bottom + 1) * T - height, width, height),
            image,
        )
        self.path_to(x + columns // 2, bottom)

    def path_to(self, x: int, bottom: int) -> None:
        self.add_road(x - 1, bottom + 1, x + 1, bottom + 1)

    def pave(self) -> None:
        """Draw the roads with fitting edges: every road is at least two tiles wide."""
        for x, y in self.road:
            n, s = (x, y - 1) in self.road, (x, y + 1) in self.road
            w, e = (x - 1, y) in self.road, (x + 1, y) in self.road
            row = 0 if not n and s else 2 if not s and n else 1
            column = 0 if not w and e else 2 if not e and w else 1
            tile = 12 + row * 12 + column
            if n and s and w and e:
                corners = [
                    ((x - 1, y - 1), 39),
                    ((x + 1, y - 1), 40),
                    ((x + 1, y + 1), 41),
                    ((x - 1, y + 1), 42),
                ]
                tile = next((t for spot, t in corners if spot not in self.road), 25)
            self.ground[y][x] = f"town:{tile}"

    def sea(self, x1: int, y1: int, x2: int, y2: int) -> None:
        """Water with a sandy edge on the land side."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                row = 0 if y == y1 and y1 else 1
                column = 2 if x == x2 and x2 < self.width - 1 else 1
                self.ground[y][x] = f"battle:{18 + row * 18 + column}"
                self.solid[y][x] = 1

    def coast(self, land) -> None:
        """Water around an island. land(x, y) says where there is ground."""
        for y in range(self.height):
            for x in range(self.width):
                if land(x, y):
                    continue
                north, south, west, east = land(x, y - 1), land(x, y + 1), land(x - 1, y), land(x + 1, y)
                row, column = 0 if north else 2 if south else 1, 0 if west else 2 if east else 1
                self.ground[y][x] = f"battle:{18 + row * 18 + column}"
                self.solid[y][x] = 1

    def free(self, x: int, y: int) -> bool:
        """True where a plant may stand: on empty grass, not next to a road or a building."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        if self.solid[y][x] or self.things[y][x] or self.ground[y][x].startswith("battle"):
            return False
        if any((x + dx, y + dy) in self.road for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            return False
        for place in self.places:
            left, top, width, height = (n // T for n in place["area"])
            if left - 1 <= x <= left + width and top - 1 <= y <= top + height + 1:
                return False
        return True

    def plant(self, tile: str, x: int, y: int) -> bool:
        """Put a plant on the map, with its lower half if it is two tiles high. All of it or nothing."""
        sheet, number = tile.split(":")
        lower = TALL.get((sheet, int(number)))
        spots = [(tile, x, y)] + ([(f"{sheet}:{lower}", x, y + 1)] if lower is not None else [])
        if not all(self.free(sx, sy) for _, sx, sy in spots):
            return False
        for name, sx, sy in spots:
            self.things[sy][sx], self.solid[sy][sx] = name, 1
        return True

    def put(self, x: int, y: int, rows: list[list[str]]) -> None:
        """Place a small scene, such as a fence or a garden, exactly here."""
        for dy, row in enumerate(rows):
            for dx, tile in enumerate(row):
                if tile:
                    self.things[y + dy][x + dx], self.solid[y + dy][x + dx] = tile, 1

    def forest(self, depth: int = 2) -> None:
        """A closed edge of trees around the map. Autumn comes in patches."""
        for y in range(self.height):
            for x in range(self.width):
                edge = min(x, y, self.width - 1 - x, self.height - 1 - y)
                if edge >= depth or (edge == depth - 1 and self.dice.random() < 0.3):
                    continue
                autumn = (x // 7 + y // 6) % 5 == 0
                tall = "town:3" if autumn else "town:4"
                small = "town:27" if autumn else "town:28"
                if self.dice.random() > 0.45 or not self.plant(tall, x, y):
                    self.plant(small, x, y)

    def grow(self, plants: list[str], amount: int) -> None:
        """Flowers in the grass, and single plants with some space around them."""
        for y in range(self.height):
            for x in range(self.width):
                if self.ground[y][x] == "town:0" and self.dice.random() < 0.12:
                    self.ground[y][x] = self.dice.choice(("town:1", "town:1", "town:2"))
        for _ in range(amount):
            x, y = self.dice.randrange(self.width), self.dice.randrange(self.height)
            near = [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2)]
            if not any(self.things[b][a] for a, b in near if 0 <= a < self.width and 0 <= b < self.height):
                self.plant(self.dice.choice(plants), x, y)

    def save(self, name: str, start: tuple[int, int]) -> None:
        def layer(number, title, rows, visible=True):
            data = [
                (FIRST[t.split(":")[0]] + int(t.split(":")[1])) if isinstance(t, str) and t else t or 0
                for row in rows
                for t in row
            ]
            return {
                "id": number,
                "name": title,
                "type": "tilelayer",
                "width": self.width,
                "height": self.height,
                "x": 0,
                "y": 0,
                "opacity": 1,
                "visible": visible,
                "data": data,
            }

        objects = [
            {
                "id": 1,
                "name": "start",
                "type": "start",
                "x": start[0],
                "y": start[1],
                "width": 0,
                "height": 0,
                "point": True,
                "rotation": 0,
                "visible": True,
            }
        ]
        for number, p in enumerate(self.places, 2):
            values = [
                {"name": "area", "type": "string", "value": ",".join(str(int(n)) for n in p["area"])},
                {"name": "image", "type": "string", "value": p["image"]},
            ]
            objects.append(
                {
                    "id": number,
                    "name": p["name"],
                    "type": p["type"],
                    "x": p["x"],
                    "y": p["y"],
                    "width": 0,
                    "height": 0,
                    "point": True,
                    "rotation": 0,
                    "visible": True,
                    "properties": values,
                }
            )
        columns = {"battle": 18}
        sheets = [
            {
                "firstgid": FIRST[n],
                "name": n,
                "image": f"../../assets/packs/tiny_{n}/tiles.png",
                "imagewidth": columns.get(n, 12) * T,
                "imageheight": 11 * T,
                "tilewidth": T,
                "tileheight": T,
                "tilecount": count,
                "columns": columns.get(n, 12),
                "margin": 0,
                "spacing": 0,
            }
            for n, count in SHEETS.items()
        ]
        data = {
            "type": "map",
            "version": "1.10",
            "tiledversion": "1.11.0",
            "orientation": "orthogonal",
            "renderorder": "right-down",
            "infinite": False,
            "width": self.width,
            "height": self.height,
            "tilewidth": T,
            "tileheight": T,
            "nextlayerid": 5,
            "nextobjectid": len(objects) + 1,
            "tilesets": sheets,
            "layers": [
                layer(1, "ground", self.ground),
                layer(2, "things", self.things),
                layer(3, "blocked", self.solid, False),
                {
                    "id": 4,
                    "name": "places",
                    "type": "objectgroup",
                    "draworder": "topdown",
                    "opacity": 1,
                    "x": 0,
                    "y": 0,
                    "visible": True,
                    "objects": objects,
                },
            ],
        }
        path = settings.CONTENT_DIR / "maps" / f"{name}.tmj"
        path.write_text(json.dumps(data), encoding="utf-8", newline="\n")
        print("wrote", path)


PLANTS = ["town:4", "town:4", "town:28", "town:5", "town:5", "town:17", "town:29", "farm:3"]
FENCE = ["town:44", "town:45", "town:45", "town:46"]


def town() -> None:
    m = Map(60, 41, 7)
    m.sea(0, 34, 8, 40)
    for y in (9, 18, 27, 36):
        m.add_road(4 if y != 36 else 9, y, 55, y + 1)
    m.add_road(54, 9, 55, 19)
    m.add_road(4, 18, 5, 28)
    m.add_road(54, 27, 55, 37)
    m.add_road(29, 9, 30, 37)
    m.building("school", 5, 7, house(5, "red", "wood"))
    m.landmark("arcade", "arcade", 11, 7, "arcade", (80, 72), 3)
    m.building("gym", 17, 7, house(7, "grey", "stone", chimney=False))
    m.landmark("fair", "fair", 26, 7, "fair", (80, 64))
    m.landmark("workshop", "door", 36, 7, "workshop", (80, 72), 3)
    m.landmark("market", "door", 48, 7, "barn", (48, 96), 4)
    m.landmark("bank", "door", 47, 16, "castle", (80, 80), 3)
    m.landmark("plot", "plot", 36, 16, "plot", (80, 48))
    m.building("library", 21, 16, house(7, "red", "stone"))
    m.landmark("spytower", "door", 15, 16, "spytower", (48, 96), 3)
    m.building("post", 7, 16, house(5, "red", "wood", chimney=False))
    m.landmark("observatory", "door", 7, 25, "observatory", (80, 64), 3)
    m.building("cafe", 17, 25, house(5, "red", "wood"))
    m.building("archive", 34, 25, house(5, "grey", "stone"))
    m.landmark("factory", "door", 41, 25, "factory", (96, 84), 4)
    m.building("press", 49, 25, house(5, "grey", "wood"))
    m.landmark("clocktower", "door", 40, 34, "clocktower", (48, 96), 3)
    m.landmark("lighthouse", "door", 13, 34, "lighthouse", (48, 96), 3)
    for x in range(6, 9):
        for y in range(34, 39):
            m.solid[y][x] = 0
    m.place("pier", "picture", 0, 0, (6 * T, 34 * T, 48, 80), "pier")
    m.place("ferry", "ferry", 7 * T + 8, 38 * T + 8, (8, 36 * T, 80, 32), "ferry")
    m.pave()
    # Small scenes that show what the buildings are for
    m.put(45, 6, [["farm:11", "farm:23"], ["farm:47", "farm:35"]])  # the market's vegetables
    m.put(52, 7, [["farm:120", "farm:122"]])
    m.put(42, 7, [["factory:73", "factory:73"]])
    m.put(3, 7, [["town:83"]])
    m.put(23, 24, [["town:92"], ["town:104"]])  # the well next to the café
    m.put(24, 25, [["town:94", "town:94"]])
    m.put(33, 14, [["town:95"], [""], ["town:95"]])
    m.put(18, 31, [FENCE])
    m.put(18, 32, [["farm:83", "farm:83", "farm:83", "farm:83"]])
    m.put(46, 31, [FENCE])
    m.put(46, 32, [["farm:42", "farm:42", "farm:30", "farm:30"]])
    m.forest()
    m.grow([*PLANTS, "town:3"], 420)
    m.save("town", (7 * T + 8, 10 * T))


def harbour() -> None:
    m = Map(60, 34, 21)
    m.sea(0, 24, 59, 33)
    for y in (9, 19):
        m.add_road(4, y, 55, y + 1)
    for x in (4, 29, 54):
        m.add_road(x, 9, x + 1, 20)
    m.landmark("guild", "door", 7, 7, "guildhall", (80, 80), 3)
    m.building("toyshop", 19, 7, house(5, "red", "wood"))
    m.building("racetrack", 34, 7, house(7, "grey", "wood", chimney=False))
    m.landmark("station", "door", 45, 7, "station", (96, 88), 3)
    m.building("townhall", 7, 17, house(7, "red", "stone"))
    m.landmark("warehouse", "door", 19, 17, "warehouse", (96, 72), 3)
    m.building("telegraph", 36, 17, house(5, "grey", "stone"))
    m.landmark("shipyard", "door", 45, 17, "shipyard", (96, 80), 3)
    m.add_road(29, 21, 30, 23)
    m.place("pier", "picture", 0, 0, (28 * T + 8, 24 * T, 48, 80), "pier")
    for x in range(29, 31):
        for y in range(24, 28):
            m.solid[y][x] = 0
    m.place("ferry", "ferry", 30 * T, 27 * T + 8, (32 * T, 26 * T, 80, 32), "ferry")
    m.add_road(40, 21, 41, 23)
    m.place("berth", "berth", 41 * T, 24 * T - 6, (39 * T, 24 * T + 10, 80, 32), "ferry")
    m.place("crane", "picture", 0, 0, (50 * T, 21 * T + 8, 48, 36), "crane")
    m.add_road(12, 21, 13, 23)  # the second pier: the ferry to the island
    m.place("pier2", "picture", 0, 0, (11 * T + 8, 24 * T, 48, 80), "pier")
    for x in range(12, 14):
        for y in range(24, 28):
            m.solid[y][x] = 0
    m.place("island_ferry", "ferry", 13 * T, 27 * T + 8, (15 * T, 26 * T, 80, 32), "ferry")
    ships = ((8, 27, 139), (12, 31, 157), (47, 28, 175), (52, 26, 141), (22, 26, 159), (43, 31, 121))
    for x, y, tile in ships:
        m.things[y][x] = f"battle:{tile}"
    m.pave()
    m.put(24, 22, [["factory:73", ""], ["factory:85", "factory:73"]])
    m.put(18, 23, [["dungeon:82", "dungeon:82"]])
    m.put(43, 22, [["", "factory:73"], ["dungeon:82", "factory:85"]])
    m.put(16, 16, [["factory:73"], ["factory:85"]])
    m.put(26, 17, [["factory:98"]])
    m.put(42, 7, [["town:95"]])
    m.put(32, 13, [FENCE])
    m.put(32, 14, [["farm:83"] * 4])
    m.forest()
    m.grow(PLANTS, 300)
    m.save("harbour", (30 * T, 22 * T))


def island() -> None:
    m = Map(46, 34, 5)

    def land(x: int, y: int) -> bool:
        """An island with cut corners."""
        x1, y1, x2, y2 = 4, 3, 41, 26
        if not (x1 <= x <= x2 and y1 <= y <= y2):
            return False
        return min(x - x1, x2 - x) // 2 + min(y - y1, y2 - y) // 2 >= 2

    m.coast(land)
    m.add_road(9, 13, 36, 14)
    m.add_road(9, 22, 36, 23)
    m.add_road(22, 13, 23, 25)
    m.landmark("maze", "door", 9, 11, "maze", (80, 72), 4)
    m.landmark("glassworks", "door", 29, 11, "glassworks", (80, 72), 3)
    m.landmark("radio", "door", 11, 20, "radio", (80, 96), 3)
    m.landmark("old_house", "door", 29, 20, "old_house", (80, 80), 3)
    m.place("pier", "picture", 0, 0, (21 * T + 8, 26 * T, 48, 80), "pier")
    for x in range(22, 24):
        for y in range(26, 31):
            m.solid[y][x] = 0
    m.place("ferry", "ferry", 23 * T, 30 * T + 8, (25 * T, 28 * T, 80, 32), "ferry")
    for x, y, tile in ((6, 30, 139), (38, 29, 157), (42, 8, 175)):
        m.things[y][x] = f"battle:{tile}"
    m.pave()
    m.put(18, 7, [["town:92"], ["town:104"]])
    m.put(36, 20, [["farm:42", "farm:30"]])
    m.put(27, 20, [["town:95"]])
    m.grow([*PLANTS, "town:3"], 260)
    m.save("island", (22 * T + 8, 17 * T))


if __name__ == "__main__":
    town()
    harbour()
    island()
