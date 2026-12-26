import json
import tempfile
from datetime import date
from pathlib import Path

from pq import FOLDER, eq, get, near, ok

SMALL = """date,temperature
2025-01-30,2.0
2025-01-31,4.0
2025-02-01,
2025-02-02,-3.5
2025-02-30,8.0
2025-07-01,31.5
2025-07-02,cold
2025-07-03,0
"""
DAYS = [
    (date(2025, 1, 30), 2.0),
    (date(2025, 1, 31), 4.0),
    (date(2025, 2, 2), -3.5),
    (date(2025, 7, 1), 31.5),
    (date(2025, 7, 3), 0.0),
]


def test_load():
    "load() keeps good rows and counts broken ones | load() behält gute Zeilen und zählt kaputte"
    load = get("main", "load")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "small.csv"
        path.write_text(SMALL, encoding="utf-8")
        result = load(path)
    ok(
        isinstance(result, tuple) and len(result) == 2,
        "load() must return two values: days, skipped",
        "load() muss zwei Werte zurückgeben: days, skipped",
    )
    days, skipped = result
    eq([tuple(d) for d in days], DAYS, "days")
    eq(skipped, 3, "skipped")


def test_real_file():
    "The real file: 361 days, 4 skipped | Die echte Datei: 361 Tage, 4 übersprungen"
    days, skipped = get("main", "load")(FOLDER / "weather.csv")
    eq((len(days), skipped), (361, 4), "days, skipped")


def test_warmest():
    "warmest() | warmest()"
    warmest = get("main", "warmest")
    eq(tuple(warmest(DAYS)), (date(2025, 7, 1), 31.5), "warmest(days)")
    eq(
        tuple(warmest([(date(2025, 1, 1), -9.0), (date(2025, 1, 2), -4.0)])),
        (date(2025, 1, 2), -4.0),
        "only negative / nur negative",
    )


def test_months():
    "monthly_average() | monthly_average()"
    found = get("main", "monthly_average")(DAYS)
    eq(sorted(found), [1, 2, 7], "months / Monate")
    for month, want in ((1, 3.0), (2, -3.5), (7, 15.75)):
        near(found[month], want, f"month {month} / Monat {month}")


def test_above():
    "days_above() | days_above()"
    above = get("main", "days_above")
    eq(above(DAYS, 2.0), 2, "days_above(days, 2.0)")
    eq(above(DAYS, 50), 0, "days_above(days, 50)")


def test_summary():
    "save_summary() writes JSON | save_summary() schreibt JSON"
    save = get("main", "save_summary")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "summary.json"
        save(DAYS, 3, path)
        ok(path.exists(), "No file was written.", "Es wurde keine Datei geschrieben.")
        data = json.loads(path.read_text(encoding="utf-8"))
    eq(
        (data.get("skipped"), data.get("warmest"), data.get("hot_days")),
        (3, "2025-07-01", 1),
        "skipped, warmest, hot_days",
    )
    near(data["months"]["7"], 15.75, 'months["7"]')


def stretch_week():
    "coldest_week() | coldest_week()"
    week = get("main", "coldest_week")
    days = [(date(2025, 1, n + 1), float(t)) for n, t in enumerate([5, 5, 1, 0, 0, 1, 0, 2, 0, 9, 9])]
    eq(week(days), date(2025, 1, 3), "coldest_week(days)")
