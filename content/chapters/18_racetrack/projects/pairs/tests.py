import time

from pq import eq, get, ok


def test_small():
    "Small lists | Kleine Listen"
    pair_sum = get("main", "pair_sum")
    eq(pair_sum([3, 8, 5, 2], 10), (1, 3), "pair_sum([3, 8, 5, 2], 10)")
    eq(pair_sum([5, 5], 10), (0, 1), "pair_sum([5, 5], 10)")
    eq(pair_sum([5, 1], 10), None, "pair_sum([5, 1], 10)")
    eq(pair_sum([], 0), None, "pair_sum([], 0)")


def test_fast():
    "100,000 numbers | 100 000 Zahlen"
    pair_sum = get("main", "pair_sum")
    numbers = list(range(0, 200_000, 2))
    start = time.perf_counter()
    eq(pair_sum(numbers, 1), None, "pair_sum(even numbers, 1)")
    seconds = time.perf_counter() - start
    ok(seconds < 1, f"That took {seconds:.1f} s.", f"Das hat {seconds:.1f} s gedauert.")
