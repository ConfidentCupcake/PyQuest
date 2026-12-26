import json
from pathlib import Path


def load(path):
    """All entries, or an empty list."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return []


def add(path, day, text):
    """Add an entry and save the file."""
    entries = load(path)
    entries.append({"day": day, "text": text})
    Path(path).write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")


def search(path, word):
    """The days of all entries that contain the word."""
    return [entry["day"] for entry in load(path) if word.lower() in entry["text"].lower()]
