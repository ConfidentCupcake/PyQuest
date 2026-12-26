from pq import eq, get


def test_names():
    "Every place of the name | Jede Stelle des Namens"
    rename = get("main", "rename")
    eq(rename("a = 1\nb = a + a", "a", "first"), "first = 1\nb = first + first", "rename(..., 'a', 'first')")


def test_others():
    "Texts, comments and longer names stay | Texte, Kommentare und längere Namen bleiben"
    rename = get("main", "rename")
    code = 'n = 1  # n\nname = n\nprint("n", n)'
    eq(rename(code, "n", "size"), 'size = 1  # n\nname = size\nprint("n", size)', "rename(..., 'n', 'size')")
