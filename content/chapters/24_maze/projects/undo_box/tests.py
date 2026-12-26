from pq import eq, get


def editor(*words):
    made = get("main", "Editor")()
    for word in words:
        made.write(word)
    return made


def test_write():
    "write() and delete() | write() und delete()"
    e = editor("Hello", " world")
    eq(e.text, "Hello world", "text")
    e.delete(3)
    eq(e.text, "Hello wo", "delete(3)")
    e.delete(0)
    eq(e.text, "Hello wo", "delete(0)")
    e.delete(99)
    eq(e.text, "", "delete(99)")


def test_undo():
    "undo() goes back step by step | undo() geht Schritt für Schritt zurück"
    e = editor("a", "b", "c")
    e.undo()
    eq(e.text, "ab", "undo 1")
    e.undo()
    e.undo()
    eq(e.text, "", "undo 3")
    e.undo()
    eq(e.text, "", "undo 4")
    e = editor("cat")
    e.delete(1)
    e.undo()
    eq(e.text, "cat", "delete + undo")


def test_redo():
    "redo() brings it back | redo() holt es wieder"
    e = editor("a", "b", "c")
    e.redo()
    eq(e.text, "abc", "redo without undo / redo ohne undo")
    e.undo()
    e.undo()
    e.redo()
    eq(e.text, "ab", "undo, undo, redo")
    e.redo()
    eq(e.text, "abc", "redo 2")
    e.undo()
    eq(e.text, "ab", "redo, undo")


def test_new_way():
    "A new change ends redo | Eine neue Änderung beendet redo"
    e = editor("a", "b")
    e.undo()
    e.write("x")
    e.redo()
    eq(e.text, "ax", "undo, write, redo")


def stretch_limit():
    "Editor(limit=3) | Editor(limit=3)"
    e = get("main", "Editor")(limit=3)
    for letter in "abcdef":
        e.write(letter)
    for _ in range(9):
        e.undo()
    eq(e.text, "abc", "limit=3, 9 x undo")
