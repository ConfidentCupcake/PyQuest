import sqlite3

from pq import eq, get, ok, source


def shop(rows):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE loans (person TEXT, tool TEXT, due TEXT, back INTEGER)")
    db.executemany("INSERT INTO loans VALUES (?, ?, ?, ?)", rows)
    return db


def test_overdue():
    "Counts only what is late and not back | Zählt nur, was überfällig und nicht zurück ist"
    db = shop([
        ("Ann", "saw", "2030-05-01", 0),
        ("Ben", "axe", "2030-04-01", 0),
        ("Ben", "rope", "2030-04-09", 0),
        ("Cem", "drill", "2030-04-01", 1),
        ("Dora", "nail", "2030-05-02", 0),
        ("Alf", "glue", "2030-04-30", 0),
    ])
    eq(get("main", "overdue")(db, "2030-05-02"), [("Ben", 2), ("Alf", 1), ("Ann", 1)], "2030-05-02")
    db.close()


def test_nobody():
    "Nobody is late | Niemand ist zu spät"
    db = shop([])
    eq(get("main", "overdue")(db, "2030-05-02"), [], "an empty table")
    db.close()


def test_safe():
    "The date comes in with ? | Das Datum kommt mit ? hinein"
    text = source("main.py")
    ok("?" in text, "Use ? for the date.", "Benutze ? für das Datum.")
