import json
from pathlib import Path

from pq import eq, get, ok, raises


def fresh(*names):
    Path("guests.db").unlink(missing_ok=True)
    return get("main", *names)


def test_add():
    "add() and entries() | add() und entries()"
    add, entries = fresh("add", "entries")
    eq(list(entries()), [], "entries()")
    add("Mia", "Lovely")
    add(" Tom ", "It's raining ")
    eq([tuple(e) for e in entries()], [("Tom", "It's raining"), ("Mia", "Lovely")], "entries()")


def test_saved():
    "The entries are in the file | Die Einträge stehen in der Datei"
    fresh("add")("Mia", "Lovely")
    eq([tuple(e) for e in get("main", "entries")()], [("Mia", "Lovely")], "after a restart / nach einem Neustart")


def test_bad():
    "Bad entries are refused | Schlechte Einträge werden abgelehnt"
    add, entries = fresh("add", "entries")
    for name, message in (("", "hi"), ("Mia", "   "), ("Mia", "x" * 201)):
        raises(ValueError, add, name, message)
    add("Mia", "x" * 200)
    eq(len(entries()), 1, "len(entries())")


def test_page():
    "page() shows everything, but harmless | page() zeigt alles, aber harmlos"
    add, page = fresh("add", "page")
    add("Mia", "I <3 radio")
    add("<script>alert(1)</script>", "hi")
    html = page()
    ok("Mia" in html and "&lt;3 radio" in html, "The entry is missing or not escaped.", "Der Eintrag fehlt oder ist nicht entschärft.")
    ok("<script>alert" not in html, "The script of a visitor would run!", "Das Skript von außen würde laufen!")
    for text in ("<form", 'name="name"', 'name="message"'):
        ok(text in html.replace("'", '"'), f"The page needs {text}", f"Der Seite fehlt {text}")


def test_get():
    "GET / and 404 | GET / und 404"
    answer = fresh("answer")
    status, text = answer("GET", "/", "")
    eq(status, 200, "GET /")
    ok("<form" in text, "GET / should return the page.", "GET / soll die Seite zurückgeben.")
    eq(answer("GET", "/cats", "")[0], 404, "GET /cats")


def test_post():
    "POST / saves the form | POST / speichert das Formular"
    answer, entries = fresh("answer", "entries")
    eq(tuple(answer("POST", "/", "name=Mia&message=Nice+day%21")), (303, "/"), "POST /")
    eq([tuple(e) for e in entries()], [("Mia", "Nice day!")], "entries()")
    eq(answer("POST", "/", "name=Mia")[0], 400, "POST / without a message / ohne Nachricht")
    eq(len(entries()), 1, "len(entries())")


def stretch_api():
    "GET /api returns JSON | GET /api gibt JSON zurück"
    add, answer = fresh("add", "answer")
    add("Mia", "Hi")
    status, text = answer("GET", "/api", "")
    eq((status, json.loads(text)), (200, [{"name": "Mia", "message": "Hi"}]), "GET /api")
