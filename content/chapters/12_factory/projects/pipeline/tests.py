from collections import Counter
from itertools import islice

from pq import FOLDER, Fail, eq, get, ok

LINES = [
    "2026-03-14 08:15 ERROR oven too hot\n",
    "\n",
    "  2026-03-14  08:16   INFO belt started  \n",
    "   \n",
    "2026-03-14 08:20 ERROR belt ERROR stuck\n",
    "2026-03-14 08:21 WARNING oven ERROR code\n",
]
CLEAN = [
    "2026-03-14 08:15 ERROR oven too hot",
    "2026-03-14 08:16 INFO belt started",
    "2026-03-14 08:20 ERROR belt ERROR stuck",
    "2026-03-14 08:21 WARNING oven ERROR code",
]


def endless():
    """A source that never ends. Whoever wants all of it is stopped."""
    for number in range(20_000):
        yield f"  2026-03-14 08:15 {'ERROR' if number % 2 else 'INFO'}  part {number}\n"
    raise Fail(
        "This station wants to read the whole source first. Use yield inside the loop.",
        "Diese Station will zuerst die ganze Quelle lesen. Nimm yield in der Schleife.",
    )


def test_clean():
    "clean() | clean()"
    eq(list(get("main", "clean")(LINES)), CLEAN, "clean(lines)")


def test_only():
    "only() looks at the third word | only() schaut auf das dritte Wort"
    eq(list(get("main", "only")(CLEAN, "ERROR")), [CLEAN[0], CLEAN[2]], 'only(lines, "ERROR")')


def test_count():
    "count_words() | count_words()"
    found = get("main", "count_words")([CLEAN[0], CLEAN[2]])
    ok(
        isinstance(found, Counter),
        "count_words() must return a Counter.",
        "count_words() muss einen Counter liefern.",
    )
    eq(dict(found), {"oven": 1, "too": 1, "hot": 1, "belt": 1, "ERROR": 1, "stuck": 1}, "count_words(lines)")


def test_lazy():
    "The stations are lazy | Die Stationen sind faul"
    clean, only = get("main", "clean", "only")
    found = list(islice(only(clean(endless()), "ERROR"), 3))
    eq(
        found,
        [f"2026-03-14 08:15 ERROR part {n}" for n in (1, 3, 5)],
        "the first three lines / die ersten drei Zeilen",
    )


def test_file():
    "All stations on the real log | Alle Stationen am echten Protokoll"
    read, clean, only, count = get("main", "read_lines", "clean", "only", "count_words")
    path = FOLDER / "factory.log"
    want = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        words = line.split()
        if words and words[2] == "ERROR":
            want.update(words[3:])
    source = read(path)
    ok(
        iter(source) is source,
        "read_lines() must be a generator, not a list.",
        "read_lines() muss ein Generator sein, keine Liste.",
    )
    eq(dict(count(only(clean(source), "ERROR"))), dict(want), "count_words(...)")


def stretch_batches():
    "batches() | batches()"
    batches = get("main", "batches")
    eq([len(b) for b in batches(["x"] * 25)], [10, 10, 5], "lengths / Längen")
    eq(list(batches([], 2)), [], "batches([], 2)")
    eq(len(next(iter(batches(endless(), 4)))), 4, "batches(endless, 4)")
