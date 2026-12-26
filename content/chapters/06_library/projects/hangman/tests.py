import ast
import random

from pq import eq, get, ok, printed, source


def test_hidden():
    "hidden() shows only guessed letters | hidden() zeigt nur geratene Buchstaben"
    hidden = get("main", "hidden")
    eq(hidden("tree", ["e"]), "__ee", 'hidden("tree", ["e"])')
    eq(hidden("loop", []), "____", 'hidden("loop", [])')
    eq(hidden("loop", ["o", "l", "p", "x"]), "loop", 'hidden("loop", ["o", "l", "p", "x"])')


def test_solved():
    "is_solved() | is_solved()"
    solved = get("main", "is_solved")
    eq(solved("tree", ["t", "r"]), False, 'is_solved("tree", ["t", "r"])')
    eq(solved("tree", ["e", "x", "r", "t"]), True, 'is_solved("tree", ["e", "x", "r", "t"])')


def test_gallows():
    "gallows() has seven different pictures | gallows() hat sieben verschiedene Bilder"
    gallows = get("main", "gallows")
    pictures = [gallows(lives) for lives in range(7)]
    ok(
        all(isinstance(p, str) for p in pictures),
        "gallows() must return a text, not print it.",
        "gallows() muss einen Text zurückgeben, nicht ausgeben.",
    )
    ok(len(set(pictures)) == 7, "Two of the pictures are the same.", "Zwei der Bilder sind gleich.")


def play(letters):
    """Play main() with prepared answers. Returns the output and how many answers were used."""
    import builtins

    main = get("main", "main")
    used, old, answers = [], builtins.input, iter(letters)

    def fake(prompt=""):
        used.append(next(answers))
        return used[-1]

    builtins.input = fake
    try:
        return printed(main), len(used)
    finally:
        builtins.input = old


def test_game():
    "main() plays until the end | main() spielt bis zum Ende"
    random.seed(4)
    _, used = play(list("abcdefghijklmnopqrstuvwxyz") * 2)
    ok(
        used < 27,
        "The game does not stop after winning or losing.",
        "Das Spiel hört nach dem Gewinnen oder Verlieren nicht auf.",
    )
    _, used = play(list("0123456789") * 2)
    eq(used, 6, "wrong guesses until the game is lost / falsche Tipps bis zum Verlieren")


def stretch_tidy():
    "Tidy: docstrings and clear names | Aufgeräumt: Docstrings und klare Namen"
    tree = ast.parse(source())
    loops = {n.target.id for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            ok(
                ast.get_docstring(node),
                f"{node.name}() has no docstring.",
                f"{node.name}() hat keinen Docstring.",
            )
            for arg in node.args.args:
                ok(
                    len(arg.arg) > 1,
                    f"The name {arg.arg} says nothing.",
                    f"Der Name {arg.arg} sagt nichts aus.",
                )
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id not in loops:
            ok(len(node.id) > 1, f"The name {node.id} says nothing.", f"Der Name {node.id} sagt nichts aus.")
