import tempfile
from pathlib import Path
import tkinter as tk

from pq import eq, get, ok, source


def window():
    root = tk.Tk()
    root.withdraw()  # the test needs no window on the screen
    return root


def pad(content=""):
    made = get("main", "Notepad")(window())
    made.text.insert("1.0", content)
    return made


def test_save():
    "save() | save()"
    path = Path(tempfile.mkdtemp()) / "a.txt"
    pad("Grüße\nfrom Mia").save(path)
    eq(path.read_text(encoding="utf-8"), "Grüße\nfrom Mia", "a.txt")


def test_load():
    "load() replaces the text | load() ersetzt den Text"
    path = Path(tempfile.mkdtemp()) / "b.txt"
    path.write_text("one\ntwo ß", encoding="utf-8")
    made = pad("old")
    made.load(path)
    eq(made.text.get("1.0", "end-1c"), "one\ntwo ß", "text")


def test_count():
    "count() | count()"
    eq(tuple(pad("a bc\nd").count()), (2, 3, 6), "'a bc\\nd'")
    eq(tuple(pad().count()), (0, 0, 0), "''")


def test_changed():
    "changed knows whether something is unsaved | changed weiß, ob etwas ungespeichert ist"
    made = pad()
    eq(made.changed, False, "new / neu")
    made.text.insert("end", "x")
    eq(made.changed, True, "after typing / nach dem Tippen")
    made.save(Path(tempfile.mkdtemp()) / "c.txt")
    eq(made.changed, False, "after saving / nach dem Speichern")


def test_menu():
    "There is a menu | Es gibt ein Menü"
    made = get("main", "Notepad")
    root = window()
    made(root)
    ok(str(root["menu"]), "The window has no menu yet.", "Das Fenster hat noch kein Menü.")


def stretch_replace():
    "replace() | replace()"
    made = pad("a cat, a dog")
    eq(made.replace("a ", "the "), 2, "replace('a ', 'the ')")
    eq(made.text.get("1.0", "end-1c"), "the cat, the dog", "text")
