import tempfile
from pathlib import Path
import tkinter as tk

from pq import eq, get, ok, source


def window():
    root = tk.Tk()
    root.withdraw()  # the test needs no window on the screen
    return root


def start(path=None):
    path = path or Path(tempfile.mkdtemp()) / "todo.json"
    return get("main", "TodoApp")(window(), path), path


def add(app, *texts):
    for text in texts:
        app.entry.delete(0, "end")
        app.entry.insert(0, text)
        app.add_button.invoke()


def shown(app):
    return list(app.listbox.get(0, "end"))


def test_add():
    "Adding tasks | Aufgaben hinzufügen"
    app, _ = start()
    add(app, "bread", "milk", "   ", "")
    eq(shown(app), ["bread", "milk"], "listbox")
    add(app, "tea")
    eq(app.entry.get(), "", "entry")
    ok("3" in str(app.info["text"]), "info should count 3 tasks.", "info soll 3 Aufgaben zählen.")


def test_delete():
    "Deleting the selected task | Die ausgewählte Aufgabe löschen"
    app, _ = start()
    add(app, "a", "b", "c")
    app.listbox.selection_clear(0, "end")
    app.delete_button.invoke()
    eq(shown(app), ["a", "b", "c"], "nothing selected / nichts ausgewählt")
    app.listbox.selection_set(1)
    app.delete_button.invoke()
    eq(shown(app), ["a", "c"], "delete b")


def test_saved():
    "Everything is still there after a restart | Nach einem Neustart ist alles noch da"
    app, path = start()
    add(app, "bread", "Käse", "tea")
    app.listbox.selection_clear(0, "end")
    app.listbox.selection_set(0)
    app.delete_button.invoke()
    again, _ = start(path)
    eq(shown(again), ["Käse", "tea"], "listbox")


def stretch_done():
    "done_button | done_button"
    app, path = start()
    add(app, "bread")
    app.listbox.selection_set(0)
    app.done_button.invoke()
    eq(shown(app), ["✓ bread"], "done")
    app.listbox.selection_set(0)
    app.done_button.invoke()
    eq(shown(app), ["bread"], "done, done")
