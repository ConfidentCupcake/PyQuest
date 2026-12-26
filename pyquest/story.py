"""The story: short scenes that belong to a moment of the game. Without any drawing."""

import tomllib

from pyquest import settings

with open(settings.CONTENT_DIR / "story.toml", "rb") as _file:
    SCENES = tomllib.load(_file)["scene"]


def is_due(scene: dict, course, save, place: str) -> bool:
    """when: "start", "map:<map>" (the first visit), "boss:<building>" or "done:<map>"."""
    kind, _, name = scene["when"].partition(":")
    if kind == "start":
        return True
    if kind == "map":
        return place == name
    if kind == "boss":
        return name in save["bosses"] and course.by_id[name].map == place
    return place == name and course.share_done(name, save) >= 1


def next_scene(course, save, place: str) -> dict | None:
    """The first scene that this player has not seen yet, although its moment has come."""
    for scene in SCENES:
        if scene["when"] not in save["story"] and is_due(scene, course, save, place):
            return scene
    return None
