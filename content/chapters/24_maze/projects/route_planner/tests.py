import tempfile
from pathlib import Path

from pq import FOLDER, eq, get, ok, run

SMALL = {"A": {"B": 9, "C": 2}, "B": {"A": 9, "D": 1}, "C": {"A": 2, "D": 3}, "D": {"B": 1, "C": 3}, "E": {}}


def test_read():
    "read_roads() | read_roads()"
    path = Path(tempfile.mkdtemp()) / "roads.txt"
    path.write_text("# a map\na, b, 4\n\n b , c,12\n", encoding="utf-8")
    eq(get("main", "read_roads")(path), {"a": {"b": 4}, "b": {"a": 4, "c": 12}, "c": {"b": 12}}, "read_roads(...)")


def test_stops():
    "stops(): the fewest stops | stops(): die wenigsten Stationen"
    stops = get("main", "stops")
    eq(stops(SMALL, "A", "B"), ["A", "B"], "stops(roads, 'A', 'B')")
    eq(len(stops(SMALL, "A", "D")), 3, "len(stops(roads, 'A', 'D'))")
    eq(stops(SMALL, "A", "A"), ["A"], "stops(roads, 'A', 'A')")
    eq(stops(SMALL, "A", "E"), None, "stops(roads, 'A', 'E')")


def test_fastest():
    "fastest(): the least time | fastest(): die wenigste Zeit"
    fastest = get("main", "fastest")
    minutes, way = fastest(SMALL, "A", "B")
    eq((minutes, list(way)), (6, ["A", "C", "D", "B"]), "fastest(roads, 'A', 'B')")
    eq(fastest(SMALL, "A", "E"), None, "fastest(roads, 'A', 'E')")


def test_town():
    "The way to the lighthouse | Der Weg zum Leuchtturm"
    read, fastest = get("main", "read_roads", "fastest")
    minutes, way = fastest(read(FOLDER / "roads.txt"), "school", "lighthouse")
    eq(minutes, 26, "minutes / Minuten")
    eq((way[0], way[-1]), ("school", "lighthouse"), "start, goal / Start, Ziel")


def test_program():
    "The program asks and answers | Das Programm fragt und antwortet"
    out = run(["school", "lighthouse"]).out
    ok("26" in out and "cafe" in out, "The output should show 26 minutes and the way.", "Die Ausgabe soll 26 Minuten und den Weg zeigen.")


def stretch_reachable():
    "reachable() | reachable()"
    reachable = get("main", "reachable")
    eq(list(reachable(SMALL, "A", 5)), ["C", "D"], "reachable(roads, 'A', 5)")
    eq(list(reachable(SMALL, "A", 0)), [], "reachable(roads, 'A', 0)")
