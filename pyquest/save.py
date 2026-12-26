"""Your progress: what is finished, what you missed, and your settings."""

import copy
import json
import os
from datetime import date, timedelta

from pyquest import settings

# A question comes back after so many days. After three right answers in a row it counts as learned,
# and from then on it only comes back now and then, so that nothing is forgotten.
GAPS = (1, 3, 7, 21, 45, 90)
LEARNED = 3
ROUNDS = 10  # so many of the best rounds are kept for every high score board

EMPTY = {
    "name": "",
    "settings": {
        "language": settings.DEFAULT_LANGUAGE,
        "music": 5,
        "sound": 7,
        "calm": False,
        "shake": True,
        "night": True,  # evening and night on the maps, like on the clock
        "text_size": 100,
        "free_play": False,
        "own_highlighter": False,
        "python": "",
    },
    "lessons": {},
    "practice": {},
    "tutorials": [],  # the games whose tutorial was played or skipped
    "projects": {},
    "stretch": {},
    "bosses": {},
    "quests": {},  # the small programs that people on the maps asked for
    "look": "",  # what the character looks like; empty: not chosen yet
    "looks": [],  # outfits the player already knows about
    "story": [],  # scenes that were shown
    "parties": [],  # finished maps that were celebrated
    "memory": {},  # question -> [step in GAPS, day it is due, times right, times wrong, last day]
    "opened": [],
    "skipped": [],  # buildings that the placement test has jumped over
    "placement": "",  # "", "no" or the day of the placement test
    "daily": {"beginner": {}, "expert": {}},  # day -> points of the first try
    "arcade": {"topics": {}, "count": 10, "calm": False},
    "typing": {
        "source": "",  # "en", "de" or "python"; empty: the language of the game
        "kind": "time",
        "amounts": {"time": 30, "words": 25},
        "punctuation": False,
        "numbers": False,
        "theme": "orchid",
        "caret": "block",
        "size": "normal",
        "live": True,  # show the speed while typing
        "clicks": True,
        "smooth": True,
        "strict": False,  # a wrong letter is not accepted
        "ghost": "off",  # "own": race against your best round, "best": against the best on this computer
    },
    "ghosts": {},  # typing board -> {"seed", "speed", "keys"}: the best round, key by key
    "scores": {},  # board -> the best rounds as [points, details, day]
    "xp": 0,
    "map": "town",
    "position": {},
    "finale": False,
}


def read(path) -> dict:
    """The data of a save file. What an older version did not know yet is filled in."""
    data = copy.deepcopy(EMPTY)
    for key, value in json.loads(path.read_text(encoding="utf-8")).items():
        if isinstance(data.get(key), dict):
            data[key].update(value)
        elif key in data:
            data[key] = value
    # Older versions only had a list of missed questions.
    for question in json.loads(path.read_text(encoding="utf-8")).get("missed", {}):
        data["memory"].setdefault(question, [0, "", 0, 1, ""])
    # The first version of the typing test kept its records in a place of its own.
    for key, speed in data["typing"].pop("best", {}).items():
        data["scores"].setdefault(f"typing/{key}", [[speed, {}, ""]])
    return data


class Save:
    """The save file. path=None keeps everything in memory, which the tests use."""

    def __init__(self, path=settings.SAVE_FILE, today=None):
        self.path = path
        self.today = today or (lambda: date.today().isoformat())
        self.data = copy.deepcopy(EMPTY)
        self.problem = None
        if path is not None and path.exists():
            try:
                self.data = read(path)
            except (ValueError, AttributeError, TypeError):
                # Never overwrite a damaged file: put it aside, so nothing is lost for good.
                self.problem = path.with_suffix(".broken.json")
                os.replace(path, self.problem)

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value

    @property
    def options(self) -> dict:
        return self.data["settings"]

    def write(self) -> None:
        """Write to a second file first, then swap: a crash can never leave half a save file."""
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        spare = self.path.with_suffix(".tmp")
        spare.write_text(json.dumps(self.data, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(spare, self.path)

    # --- progress ---------------------------------------------------------
    @staticmethod
    def level_for(xp: int) -> int:
        """Level 1 at 0 XP. Each level needs 50 XP more than the one before (100, 150, 200, ...)."""
        level, need = 1, 100
        while xp >= need:
            xp -= need
            level, need = level + 1, need + 50
        return level

    @property
    def level(self) -> int:
        return self.level_for(self.data["xp"])

    def finish(self, kind: str, key: str, xp: int) -> int:
        """Mark something as done. The XP is given only the first time. Returns the XP gained."""
        gained = 0 if key in self.data[kind] else xp
        self.data[kind].setdefault(key, self.today())
        self.data["xp"] += gained
        self.write()
        return gained

    # --- high scores --------------------------------------------------------
    def best(self, board: str) -> float:
        rounds = self.data["scores"].get(board)
        return rounds[0][0] if rounds else 0

    def score(self, board: str, points: float, **info) -> bool:
        """Keep a round if it is one of the best. Returns whether it is the new best one."""
        record = points > self.best(board)
        if points > 0:
            rounds = [*self.data["scores"].get(board, []), [points, info, self.today()]]
            rounds.sort(key=lambda entry: -entry[0])  # equal rounds stay in the order they were played
            self.data["scores"][board] = rounds[:ROUNDS]
        return record

    def merge(self, board: str, entry: list) -> None:
        """A round from another computer. It counts here if it is better."""
        if entry[0] > self.best(board):
            rounds = [entry, *self.data["scores"].get(board, [])]
            self.data["scores"][board] = rounds[:ROUNDS]

    # --- what you remember --------------------------------------------------
    def after(self, days: int) -> str:
        return (date.fromisoformat(self.today()) + timedelta(days=days)).isoformat()

    def miss(self, question_id: str) -> None:
        """Wrong: the question starts again and comes back tomorrow."""
        _, _, right, wrong, _ = self.data["memory"].get(question_id, (0, "", 0, 0, ""))
        self.data["memory"][question_id] = [0, self.after(GAPS[0]), right, wrong + 1, self.today()]

    def right(self, question_id: str) -> None:
        """Right on the day it is due: the next gap is longer. More often on one day changes nothing."""
        new = (LEARNED - 1, "", 0, 0, "")  # right at the first try: this one is known
        step, due, right, wrong, _ = self.data["memory"].get(question_id, new)
        if due <= self.today():
            step = min(step + 1, len(GAPS) - 1)
            due = self.after(GAPS[step])
        self.data["memory"][question_id] = [step, due, right + 1, wrong, self.today()]

    @property
    def missed(self) -> list[str]:
        """The questions that are not learned yet."""
        return [key for key, entry in self.data["memory"].items() if entry[0] < LEARNED]

    @property
    def due(self) -> list[str]:
        """The questions to repeat today: the missed ones first."""
        today = self.today()
        found = [(entry[0], entry[1], key) for key, entry in self.data["memory"].items() if entry[1] <= today]
        return [key for _, _, key in sorted(found)]
