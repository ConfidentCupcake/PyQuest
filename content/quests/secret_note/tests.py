from pq import FOLDER, eq, get


def test_message():
    "The message in the right order | Die Nachricht in der richtigen Reihenfolge"
    message = get("main", "message")
    eq(message(str(FOLDER / "pieces.txt")), "whoever reads this please finish me and show me the way home", "pieces.txt")


def test_numbers():
    "10 comes after 9, and damaged lines are left out | 10 kommt nach 9, und Beschädigtes fällt weg"
    path = FOLDER / "test_pieces.txt"
    try:
        path.write_text("10:c\n9:b\n\nx:no\n1:a\nnothing\n", encoding="utf-8")
        eq(get("main", "message")(str(path)), "a b c", "10:c, 9:b, x:no, 1:a")
    finally:
        path.unlink(missing_ok=True)
