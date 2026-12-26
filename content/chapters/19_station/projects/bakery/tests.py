import threading
import time

from pq import eq, get, ok


def test_order():
    "Results in the right order | Ergebnisse in der richtigen Reihenfolge"

    def bake(n):
        time.sleep(0.05 * (3 - n))
        return n * 10

    eq(get("main", "bake_all")([0, 1, 2], bake, 3), [0, 10, 20], "bake_all([0, 1, 2], ...)")


def test_together():
    "Really at the same time | Wirklich gleichzeitig"
    start = time.perf_counter()
    names = set()

    def bake(n):
        names.add(threading.get_ident())
        time.sleep(0.2)

    get("main", "bake_all")(range(8), bake, 4)
    seconds = time.perf_counter() - start
    ok(seconds < 1.2, f"That took {seconds:.1f} s.", f"Das hat {seconds:.1f} s gedauert.")
    ok(len(names) <= 4, "There are more threads than bakers.", "Es sind mehr Threads als Bäcker.")


def test_burnt():
    "One burnt loaf | Ein verbranntes Brot"
    eq(get("main", "bake_all")([2, 0, 4], lambda n: 8 // n, 2), [4, None, 2], "bake_all([2, 0, 4], ...)")
