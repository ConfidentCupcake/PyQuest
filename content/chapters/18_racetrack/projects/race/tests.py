import ast
import random

from pq import eq, get, ok, source


class Card:
    """A value that counts every comparison."""

    used = 0

    def __init__(self, value, tag=0):
        self.value, self.tag = value, tag

    def __eq__(self, other):
        Card.used += 1
        return self.value == other.value

    def __lt__(self, other):
        Card.used += 1
        return self.value < other.value

    def __gt__(self, other):
        return other < self

    def __le__(self, other):
        Card.used += 1
        return self.value <= other.value

    def __ge__(self, other):
        return other <= self


def count(function, values, *args):
    Card.used = 0
    result = function([Card(v) for v in values], *args)
    return result, Card.used


def search(name):
    function = get("algorithms", name)
    items = [3, 8, 15, 21, 40]
    for index, item in enumerate(items):
        eq(function(items, item), index, f"{name}({items}, {item})")
    eq(function(items, 9), None, f"{name}({items}, 9)")
    eq(function(items, 99), None, f"{name}({items}, 99)")
    eq(function([], 1), None, f"{name}([], 1)")


def sort(name):
    function = get("algorithms", name)
    for items in ([5, 2, 9, 1, 5], [], [1], [2, 1], [3, 3, 3], list(range(20, 0, -1))):
        before = items[:]
        eq(function(items), sorted(before), f"{name}({before})")
        eq(items, before, "the original list afterwards / die Originalliste danach")


def test_searches():
    "Both searches find everything | Beide Suchen finden alles"
    search("linear_search")
    search("binary_search")


def test_selection():
    "selection_sort() | selection_sort()"
    sort("selection_sort")


def test_merge():
    "merge_sort() | merge_sort()"
    sort("merge_sort")


def test_binary_fast():
    "Binary search: at most 25 comparisons | Binäre Suche: höchstens 25 Vergleiche"
    function = get("algorithms", "binary_search")
    for wanted in (0, 499, 998, 1001):
        _, used = count(function, range(0, 2000, 2), Card(wanted))
        ok(used <= 25, f"{used} comparisons for 1000 elements.", f"{used} Vergleiche bei 1000 Elementen.")


def test_merge_fast():
    "Merge sort: at most 2500 comparisons | Merge Sort: höchstens 2500 Vergleiche"
    values = random.Random(3).sample(range(1000), 256)
    result, used = count(get("algorithms", "merge_sort"), values)
    eq([c.value for c in result], sorted(values), "merge_sort(...)")
    ok(0 < used <= 2500, f"{used} comparisons for 256 elements.", f"{used} Vergleiche bei 256 Elementen.")


def test_own_work():
    "No sorted(), .sort() or .index() | Kein sorted(), .sort() oder .index()"
    nodes = list(ast.walk(ast.parse(source("algorithms.py"))))
    names = {n.id for n in nodes if isinstance(n, ast.Name)}
    methods = {n.attr for n in nodes if isinstance(n, ast.Attribute)}
    ok(
        not names & {"sorted", "bisect", "heapq"} and not methods & {"sort", "index"},
        "Write the algorithm yourself.",
        "Schreib den Algorithmus selbst.",
    )


def stretch_stable():
    "merge_sort() is stable | merge_sort() ist stabil"
    cards = [Card(v, n) for n, v in enumerate([2, 1, 2, 1, 2, 1, 1, 2])]
    result = [(c.value, c.tag) for c in get("algorithms", "merge_sort")(cards)]
    eq(result, [(1, 1), (1, 3), (1, 5), (1, 6), (2, 0), (2, 2), (2, 4), (2, 7)], "(value, old position)")
