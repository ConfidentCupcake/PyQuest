import sqlite3


def open_db(path):
    """Open the database and create the table if needed."""
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS scores (player TEXT, points INTEGER)")
    return db


def add(db, player, points):
    """Save a score for good."""
    with db:
        db.execute("INSERT INTO scores VALUES (?, ?)", (player, points))


def top(db, count):
    """The best score of each player, best first."""
    return db.execute(
        "SELECT player, MAX(points) AS best FROM scores "
        "GROUP BY player ORDER BY best DESC, player LIMIT ?",
        (count,),
    ).fetchall()
