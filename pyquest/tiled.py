"""Reading maps made with the Tiled editor (JSON format)."""

import json
from dataclasses import dataclass

import pygame

from pyquest import settings

T = settings.TILE


@dataclass
class Place:
    """A door, a sign or a picture on the map. x and y are the middle of its bottom edge, in pixels."""

    name: str
    kind: str
    x: float
    y: float
    area: pygame.Rect  # the part of the map that is dark while the building is closed
    image: str = ""


class TileMap:
    """Tile layers named "ground" and "things", a hidden layer "blocked" and an object layer "places"."""

    def __init__(self, name: str):
        path = settings.CONTENT_DIR / "maps" / f"{name}.tmj"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.width, self.height = data["width"], data["height"]
        self.sheets = sorted((s["firstgid"], s["name"]) for s in data["tilesets"])
        layers = {layer["name"]: layer for layer in data["layers"]}
        self.ground, self.things = layers["ground"]["data"], layers["things"]["data"]
        self.blocked = layers["blocked"]["data"]
        self.places, self.start = [], (0, 0)
        for item in layers["places"]["objects"]:
            values = {p["name"]: p["value"] for p in item.get("properties", [])}
            if item["type"] == "start":
                self.start = (item["x"], item["y"])
                continue
            area = pygame.Rect([int(n) for n in values.get("area", "0,0,0,0").split(",")])
            self.places.append(
                Place(item["name"], item["type"], item["x"], item["y"], area, values.get("image", ""))
            )

    def tile(self, gid: int) -> tuple[str, int]:
        first, name = [s for s in self.sheets if s[0] <= gid][-1]
        return name, gid - first

    def is_blocked(self, x: float, y: float) -> bool:
        column, row = int(x // T), int(y // T)
        if not (0 <= column < self.width and 0 <= row < self.height):
            return True
        return bool(self.blocked[row * self.width + column])

    def paint(self, art, layer: list, surface: pygame.Surface) -> None:
        for number, gid in enumerate(layer):
            if gid:
                surface.blit(art.tile(*self.tile(gid)), (number % self.width * T, number // self.width * T))
