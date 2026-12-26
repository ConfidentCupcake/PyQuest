import sqlite3
from contextlib import closing
from html import escape
from urllib.parse import parse_qs


def add(name, message):
    ...  # your code


def entries():
    return []


def page():
    return "<h1>Guest book</h1>"


def answer(method, path, body=""):
    return 404, "Not found"


if __name__ == "__main__":
    print(answer("GET", "/"))
