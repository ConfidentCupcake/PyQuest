from pq import eq, get, ok


def pieces(code):
    return [tuple(p) for p in get("highlighter", "highlight")(code)]


def named(code):
    lines = code.split("\n")
    return [(lines[row - 1][a:b], kind) for row, a, b, kind in pieces(code)]


def test_example():
    "The example x = 5 | Das Beispiel x = 5"
    eq(
        pieces("x = 5"),
        [(1, 0, 1, "plain"), (1, 2, 3, "operator"), (1, 4, 5, "number")],
        'highlight("x = 5")',
    )


def test_kinds():
    "Keywords, built-ins, comments, strings | Schlüsselwörter, Eingebautes, Kommentare, Strings"
    found = dict(named('for n in range(3):  # go\n    print("hi", n)'))
    for text, kind in (
        ("for", "keyword"),
        ("in", "keyword"),
        ("range", "builtin"),
        ("# go", "comment"),
        ("print", "builtin"),
        ('"hi"', "string"),
        ("n", "plain"),
        ("3", "number"),
    ):
        eq(found.get(text), kind, text)


def test_def():
    "Names after def and class | Namen nach def und class"
    found = dict(named("class Lamp:\n    def light(self):\n        return True"))
    for text, kind in (
        ("Lamp", "def"),
        ("light", "def"),
        ("self", "plain"),
        ("True", "keyword"),
        ("def", "keyword"),
    ):
        eq(found.get(text), kind, text)


def test_lines():
    "Strings over several lines | Strings über mehrere Zeilen"
    found = [p for p in pieces('a = """one\ntwo\nthree""" + b') if p[3] == "string"]
    eq(
        found,
        [(1, 4, 10, "string"), (2, 0, 3, "string"), (3, 0, 8, "string")],
        "string pieces / String-Stücke",
    )


def test_unfinished():
    "Unfinished code never crashes | Unfertiger Code stürzt nie ab"
    ok(
        ("print", "builtin") in named("print(1 + 2"),
        "For 'print(1 + 2' the first pieces are missing.",
        "Bei 'print(1 + 2' fehlen die ersten Stücke.",
    )
    ok(
        ("x", "plain") in named('x = 1\ny = "open'),
        "Everything before the open quote must keep its colour.",
        "Alles vor dem offenen Anführungszeichen muss seine Farbe behalten.",
    )
    for code in ("", "\n\n", "'''", "if x:\n        a\n   b", "def f(", "€ = 5", "x = (]", "  "):
        ok(
            isinstance(pieces(code), list),
            f"{code!r} must give a list.",
            f"{code!r} muss eine Liste ergeben.",
        )
    eq(pieces(""), [], 'highlight("")')


def test_fstring():
    "f-strings | f-Strings"
    kinds = {kind for text, kind in named('t = f"n is {n}"') if "n is" in text}
    eq(kinds, {"string"}, "the text of an f-string / der Text eines f-Strings")


def stretch_decorator():
    "Decorators | Dekoratoren"
    found = named("@timer\ndef f():\n    pass")
    eq(found[:2], [("@", "decorator"), ("timer", "decorator")], "@timer")
    ok(
        ("@", "operator") in named("c = a @ b"),
        "In a @ b, the @ is an operator.",
        "In a @ b ist das @ ein Operator.",
    )
