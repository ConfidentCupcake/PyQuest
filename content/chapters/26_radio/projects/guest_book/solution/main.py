import json
import sqlite3
from contextlib import closing
from html import escape
from urllib.parse import parse_qs

PAGE = """<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Guest book</title></head>
<body>
<h1>Guest book</h1>
<form method="post">
  <input name="name" placeholder="Your name">
  <input name="message" placeholder="Your message">
  <button>Send</button>
</form>
<ul>
{items}
</ul>
</body>
</html>"""


def connect():
    db = sqlite3.connect("guests.db")
    db.execute("CREATE TABLE IF NOT EXISTS guests (id INTEGER PRIMARY KEY, name TEXT, message TEXT)")
    return db


def add(name, message):
    name, message = name.strip(), message.strip()
    if not name or not message:
        raise ValueError("Please fill in both fields.")
    if len(message) > 200:
        raise ValueError("The message may have 200 letters.")
    with closing(connect()) as db, db:
        db.execute("INSERT INTO guests (name, message) VALUES (?, ?)", (name, message))


def entries():
    with closing(connect()) as db:
        return db.execute("SELECT name, message FROM guests ORDER BY id DESC").fetchall()


def page():
    items = [f"<li><b>{escape(name)}</b>: {escape(message)}</li>" for name, message in entries()]
    return PAGE.format(items="\n".join(items))


def answer(method, path, body=""):
    if path == "/api" and method == "GET":
        return 200, json.dumps([{"name": name, "message": message} for name, message in entries()])
    if path != "/":
        return 404, "Not found"
    if method == "GET":
        return 200, page()
    form = parse_qs(body)
    try:
        add(form.get("name", [""])[0], form.get("message", [""])[0])
    except ValueError as error:
        return 400, str(error)
    return 303, "/"


if __name__ == "__main__":
    print(answer("GET", "/"))
