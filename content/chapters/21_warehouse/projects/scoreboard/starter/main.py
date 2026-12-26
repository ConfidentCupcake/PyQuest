import sqlite3


def open_db(path):
    """Open the database and create the table if needed."""
    return sqlite3.connect(path)


def add(db, player, points):
    """Save a score for good."""


def top(db, count):
    """The best score of each player, best first."""
