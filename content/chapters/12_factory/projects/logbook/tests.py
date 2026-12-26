from pq import eq, get, ok

LINES = [
    "08:15 ERROR belt: too hot",
    "08:16 INFO press: started",
    "something else",
    "08:20 ERROR oven: door: open",
    "08:22 ERROR oven: smoke",
]


def test_parse():
    "parse() | parse()"
    parse = get("main", "parse")
    eq(parse(LINES[0]), ("08:15", "ERROR", "belt", "too hot"), f"parse({LINES[0]!r})")
    eq(parse(LINES[2]), None, f"parse({LINES[2]!r})")
    eq(parse(LINES[3])[3], "door: open", "the message of the oven")


def test_errors():
    "errors() is a generator | errors() ist ein Generator"
    found = get("main", "errors")(LINES)
    ok(
        iter(found) is found,
        "errors() should yield, not return a list.",
        "errors() soll yield benutzen, keine Liste.",
    )
    eq([entry[2] for entry in found], ["belt", "oven", "oven"], "the machines")


def test_worst():
    "worst() | worst()"
    worst = get("main", "worst")
    eq(worst(LINES), "oven", "worst(lines)")
    eq(worst([]), None, "worst([])")
