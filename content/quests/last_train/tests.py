import time

from pq import eq, get, ok

DAY = ["06:00", "12:30", "22:15"]


def test_today():
    "The next trains of today | Die nächsten Züge von heute"
    find = get("main", "next_trains")
    eq(find(DAY, "05:00", 2), ["06:00", "12:30"], '"05:00", 2')
    eq(find(DAY, "12:30", 1), ["12:30"], '"12:30", 1')


def test_tomorrow():
    "Goes on with the next day | Geht am nächsten Tag weiter"
    find = get("main", "next_trains")
    eq(find(DAY, "13:00", 2), ["22:15", "06:00"], '"13:00", 2')
    eq(find(DAY, "23:00"), DAY, '"23:00"')
    eq(find(DAY, "13:00", 9), ["22:15", "06:00", "12:30"], '"13:00", 9')
    eq(find([], "13:00"), [], "no trains")


def test_fast():
    "Fast, even with a long list | Schnell, auch bei einer langen Liste"
    find = get("main", "next_trains")
    trains = [f"{n:07}" for n in range(200_000)]
    start = time.perf_counter()
    for _ in range(300):
        find(trains, "0150000")
    seconds = time.perf_counter() - start
    ok(seconds < 1.0, "300 searches took too long. Do you look at every train?", "300 Suchen haben zu lange gedauert. Siehst du jeden Zug an?")
