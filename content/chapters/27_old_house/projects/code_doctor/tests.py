from pq import eq, get, ok, run

CODE = """
LIMIT = 30
SIZES = [40, 50]

class Shop:
    def price(self, n):
        \'\'\'What it costs.\'\'\'
        x = n * 7
        if n > LIMIT:
            x = x - 7
        return x

def f(a, b=2.5):
    for _ in range(3):
        a += b
    return True
"""


def test_outline():
    "outline() | outline()"
    eq([tuple(p) for p in get("main", "outline")(CODE)], [(5, "Shop"), (6, "price"), (13, "f")], "outline(source)")


def test_long():
    "long_functions() | long_functions()"
    find = get("main", "long_functions")
    eq(list(find(CODE, 3)), ["price", "f"], "long_functions(source, 3)")
    eq(list(find(CODE, 4)), ["price"], "long_functions(source, 4)")
    eq(list(find(CODE, 6)), [], "long_functions(source, 6)")


def test_short():
    "short_names() | short_names()"
    eq(list(get("main", "short_names")(CODE)), ["a", "b", "f", "n", "x"], "short_names(source)")


def test_magic():
    "magic_numbers() | magic_numbers()"
    eq(list(get("main", "magic_numbers")(CODE)), [2.5, 3, 7], "magic_numbers(source)")


def test_report():
    "The report about patient.py | Der Bericht über patient.py"
    ok("shipping" in run().out, "The report should name the functions of patient.py.", "Der Bericht soll die Funktionen aus patient.py nennen.")


def stretch_docstring():
    "without_docstring() | without_docstring()"
    eq(list(get("main", "without_docstring")(CODE)), ["f"], "without_docstring(source)")
