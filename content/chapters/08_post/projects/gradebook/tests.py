from pq import eq, get, ok


def test_add():
    "add_points() | add_points()"
    add = get("main", "add_points")
    book = {"Ann": [90]}
    add(book, "Ann", 80)
    add(book, "Ben", 45)
    eq(book, {"Ann": [90, 80], "Ben": [45]}, "book")
    add(book, "Cem", 1)
    eq(book["Cem"], [1], 'book["Cem"]')


def test_average():
    "average(), also without points | average(), auch ohne Punkte"
    average = get("main", "average")
    eq(average([90, 80]), 85.0, "average([90, 80])")
    eq(average([]), None, "average([])")
    points = [3, 1, 2]
    average(points)
    eq(points, [3, 1, 2], "points after average(points)")


def test_best():
    "best_students(), also for a tie | best_students(), auch bei Gleichstand"
    best = get("main", "best_students")
    eq(best({"Ann": [90, 80], "Ben": [45]}), ["Ann"], "best_students(...)")
    found = best({"Ann": [80], "Ben": [70, 90], "Cem": [10], "Dora": []})
    ok(
        isinstance(found, list),
        "best_students() must return a list.",
        "best_students() muss eine Liste liefern.",
    )
    eq(sorted(found), ["Ann", "Ben"], "tie / Gleichstand")


def test_report():
    "report() is an aligned table | report() ist eine ausgerichtete Tabelle"
    report = get("main", "report")
    text = report({"Ben": [], "Ann": [90, 80]})
    ok(isinstance(text, str), "report() must return a text.", "report() muss einen Text zurückgeben.")
    eq(text.strip("\n").split("\n"), ["Ann         85.0", "Ben            -"], "report(...)")


def stretch_failed():
    "failed() returns a set | failed() liefert eine Menge"
    failed = get("main", "failed")
    book = {"Ann": [90, 49], "Ben": [50], "Cem": []}
    eq(failed(book), {"Ann"}, "failed(book)")
    eq(failed(book, 60), {"Ann", "Ben"}, "failed(book, 60)")
