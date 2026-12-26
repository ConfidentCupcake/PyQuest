import tempfile
from pathlib import Path

from pq import eq, run

TEXT = "The ship\nharbour\nship and Ship\n"


def find(*args):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "text.txt"
        path.write_text(TEXT, encoding="utf-8")
        return run(file="find.py", args=[args[0], str(path), *args[1:]], ok_code=False)


def test_find():
    "Lines with numbers | Zeilen mit Nummern"
    eq(find("ship").lines, ["1: The ship", "3: ship and Ship"], "find.py ship")
    eq(find("Ship").lines, ["3: ship and Ship"], "find.py Ship")


def test_options():
    "-i and --count | -i und --count"
    eq(find("SHIP", "-i").lines, ["1: The ship", "3: ship and Ship"], "find.py SHIP -i")
    eq(find("ship", "--count").lines, ["2"], "find.py ship --count")


def test_code():
    "The exit code | Der Exit-Code"
    eq(find("ship").code, 0, "the exit code for ship")
    eq(find("whale").code, 1, "the exit code for whale")
