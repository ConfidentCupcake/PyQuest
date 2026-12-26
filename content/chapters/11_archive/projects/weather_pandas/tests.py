import csv
import tempfile
from datetime import date
from pathlib import Path

from pq import FOLDER, Fail, eq, get, near, ok


def reference():
    """The same results without pandas."""
    days = []
    with open(FOLDER / "weather.csv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            try:
                days.append((date.fromisoformat(row["date"]), float(row["temperature"])))
            except ValueError:
                pass
    return days


def table():
    return get("main", "load")(FOLDER / "weather.csv")


def test_load():
    "load() keeps 361 good rows | load() behält 361 gute Zeilen"
    eq(len(table()), 361, "rows / Zeilen")


def test_warmest():
    "warmest() | warmest()"
    near(float(get("main", "warmest")(table())), max(t for _, t in reference()), "warmest(table)")


def test_months():
    "monthly_average() | monthly_average()"
    found = get("main", "monthly_average")(table())
    eq(sorted(int(m) for m in found), list(range(1, 13)), "months / Monate")
    for month in range(1, 13):
        values = [t for d, t in reference() if d.month == month]
        near(float(found[month]), sum(values) / len(values), f"month {month} / Monat {month}")


def test_above():
    "days_above() | days_above()"
    eq(
        int(get("main", "days_above")(table(), 20)),
        sum(t > 20 for _, t in reference()),
        "days_above(table, 20)",
    )


def stretch_chart():
    "chart() saves a picture | chart() speichert ein Bild"
    chart = get("main", "chart")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "chart.png"
        try:
            chart(table(), path)
        except ImportError:
            raise Fail("matplotlib is not installed.", "matplotlib ist nicht installiert.") from None
        ok(
            path.exists() and path.read_bytes().startswith(b"\x89PNG"),
            "No PNG was written.",
            "Es wurde kein PNG geschrieben.",
        )
