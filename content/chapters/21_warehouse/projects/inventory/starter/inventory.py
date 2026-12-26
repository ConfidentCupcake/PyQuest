# Harbour inventory
import sqlite3


def connect(path):
    """Open the database and create the tables."""
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS goods (id INTEGER PRIMARY KEY, name TEXT)")
    return db


def add_goods(db, name):
    """Add a new product."""
    with db:
        db.execute("INSERT INTO goods (name) VALUES (?)", (name,))


if __name__ == "__main__":
    db = connect(":memory:")
    add_goods(db, "rope")
    print(db.execute("SELECT * FROM goods").fetchall())
