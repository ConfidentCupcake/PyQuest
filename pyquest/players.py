"""Everybody who plays on this computer. Each player has a save file and a projects folder.

The first player keeps the files the game had before there were several players: save.json and
projects/. All others live in players/2, players/3 and so on.
"""

import json
import os
from pathlib import Path

from pyquest import settings
from pyquest.cloud import Account
from pyquest.save import Save, read

FIRST = "1"


class Players:
    """folder=None keeps everything in memory, with only one player. The tests use it."""

    def __init__(self, folder: Path | None = settings.USER_DIR):
        self.folder = folder

    def home(self, player: str) -> Path:
        return self.folder if player == FIRST else self.folder / "players" / player

    def ids(self) -> list[str]:
        if self.folder is None or not (self.folder / "players").is_dir():
            return [FIRST]
        others = [f.name for f in (self.folder / "players").iterdir() if f.is_dir() and f.name.isdecimal()]
        return [FIRST, *sorted(others, key=int)]

    @property
    def current(self) -> str:
        """Who played last."""
        try:
            player = json.loads((self.folder / "players.json").read_text(encoding="utf-8"))["current"]
        except (OSError, ValueError, KeyError, TypeError):
            return FIRST  # no such file yet, or a damaged one
        return player if player in self.ids() else FIRST

    def choose(self, player: str) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        spare = self.folder / "players.tmp"
        spare.write_text(json.dumps({"current": player}), encoding="utf-8")
        os.replace(spare, self.folder / "players.json")

    def add(self, name: str, options: dict) -> str:
        """A new player, who starts with the settings that are in use now. Returns the id."""
        player = str(max(map(int, self.ids())) + 1)
        save = Save(self.home(player) / "save.json")
        save["name"] = name
        save.options.update(options, free_play=False, own_highlighter=False)
        save.write()
        return player

    def save(self, player: str) -> Save:
        return Save(self.home(player) / "save.json")

    def account(self, player: str) -> Account:
        """The online account of a player. It is empty until the player has signed up."""
        return Account(self.folder and self.home(player) / "account.json")

    def projects(self, player: str) -> Path:
        return self.home(player) / "projects"

    def data(self, player: str) -> dict | None:
        """What a player has reached, only to look at. None if there is no file that can be read."""
        try:
            return read(self.home(player) / "save.json")
        except (OSError, ValueError, AttributeError, TypeError):
            return None
