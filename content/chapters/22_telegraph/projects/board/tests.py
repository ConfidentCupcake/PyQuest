import socket
import time

import ferry_server
from pq import eq, get, ok, raises

ADDRESS = ferry_server.start()


def nobody():
    """An address where nobody answers."""
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        return f"http://127.0.0.1:{free.getsockname()[1]}/departures"


def test_fetch():
    "fetch() loads the departures | fetch() lädt die Abfahrten"
    eq(get("board", "fetch")(ADDRESS + "/departures"), ferry_server.DEPARTURES, 'fetch(".../departures")')


def test_errors():
    "Every problem becomes a BoardError | Jedes Problem wird zum BoardError"
    fetch, error = get("board", "fetch", "BoardError")
    for page in ("/error", "/nothing", "/broken", "/incomplete"):
        try:
            raises(error, fetch, ADDRESS + page)
        except Exception as problem:
            problem.en, problem.de = f"{page}: {problem.en}", f"{page}: {problem.de}"
            raise
    raises(error, fetch, nobody())


def test_slow():
    "A slow server is not waited for | Auf einen langsamen Server wird nicht gewartet"
    fetch, error = get("board", "fetch", "BoardError")
    start = time.perf_counter()
    raises(error, fetch, ADDRESS + "/slow")
    ok(
        time.perf_counter() - start < 2.5,
        "fetch() waited longer than its timeout.",
        "fetch() hat länger gewartet als der Timeout.",
    )


def test_table():
    "table() is sorted and shows delays | table() ist sortiert und zeigt Verspätungen"
    lines = get("board", "table")(ferry_server.DEPARTURES).strip("\n").split("\n")
    eq(len(lines), 3, "lines / Zeilen")
    for line, parts in zip(
        lines,
        (
            ("08:15", "Gull Island", "2"),
            ("09:05", "Lighthouse Point", "1", "+5"),
            ("10:40", "Seal Rock", "1", "+15"),
        ),
    ):
        ok(
            all(p in line for p in parts),
            f"The line {line!r} should contain {', '.join(parts)}.",
            f"Die Zeile {line!r} soll {', '.join(parts)} enthalten.",
        )
    ok(
        "+" not in lines[0],
        "A punctual ferry needs no plus sign.",
        "Eine pünktliche Fähre braucht kein Pluszeichen.",
    )


def test_board():
    "board() never crashes | board() stürzt nie ab"
    board = get("board", "board")
    ok("Gull Island" in board(ADDRESS + "/departures"), "The table is missing.", "Die Tabelle fehlt.")
    for url in (ADDRESS + "/error", ADDRESS + "/broken", nobody()):
        text = board(url)
        ok(
            isinstance(text, str) and text.strip(),
            "In case of a problem, board() must return a message.",
            "Bei einem Problem muss board() eine Meldung zurückgeben.",
        )


def stretch_retry():
    "fetch_with_retry() | fetch_with_retry()"
    retry, error = get("board", "fetch_with_retry", "BoardError")
    ferry_server.Office.calls = 0
    eq(len(retry(ADDRESS + "/shaky", tries=3, wait=0.05)), 3, "the third attempt / der dritte Versuch")
    ferry_server.Office.calls = 0
    raises(error, lambda: retry(ADDRESS + "/shaky", tries=2, wait=0.05))
