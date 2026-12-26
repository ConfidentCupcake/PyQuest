import tempfile
from pathlib import Path

from pq import eq, get


def test_top():
    "The best of everybody | Das Beste von allen"
    open_db, add, top = get("main", "open_db", "add", "top")
    db = open_db(":memory:")
    for player, points in (("Ann", 5), ("Ben", 9), ("Ann", 7), ("Cem", 7), ("Ben", 1)):
        add(db, player, points)
    eq(top(db, 9), [("Ben", 9), ("Ann", 7), ("Cem", 7)], "top(db, 9)")
    eq(top(db, 1), [("Ben", 9)], "top(db, 1)")


def test_names():
    "Dangerous names | Gefährliche Namen"
    open_db, add, top = get("main", "open_db", "add", "top")
    db = open_db(":memory:")
    add(db, "O'Neil'); DROP TABLE scores; --", 3)
    eq(top(db, 5), [("O'Neil'); DROP TABLE scores; --", 3)], "top(db, 5)")


def test_saved():
    "Still there after closing | Nach dem Schließen noch da"
    open_db, add, top = get("main", "open_db", "add", "top")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "scores.db"
        db = open_db(path)
        add(db, "Ann", 5)
        db.close()
        db = open_db(path)
        eq(top(db, 5), [("Ann", 5)], "top(db, 5)")
        db.close()
