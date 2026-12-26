import json
import tempfile
from pathlib import Path

from pq import eq, get


def test_missing():
    "A missing or broken file | Eine fehlende oder kaputte Datei"
    load = get("main", "load")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "diary.json"
        eq(load(path), [], "load(missing file)")
        path.write_text("[{", encoding="utf-8")
        eq(load(path), [], "load(broken file)")


def test_add():
    "add() keeps everything | add() behält alles"
    add, load = get("main", "add", "load")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "diary.json"
        add(path, "Monday", "Früh auf")
        add(path, "Tuesday", "Rain")
        eq(load(path)[0], {"day": "Monday", "text": "Früh auf"}, "load(path)[0]")
        eq(len(json.loads(path.read_text(encoding="utf-8"))), 2, "entries in the file")


def test_search():
    "search() | search()"
    add, search = get("main", "add", "search")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "diary.json"
        add(path, "Monday", "Rain all day")
        add(path, "Tuesday", "Sun")
        eq(search(path, "rain"), ["Monday"], 'search(path, "rain")')
