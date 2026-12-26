from pq import eq, run


def test_list():
    "Sorted, every thing once | Sortiert, jede Sache einmal"
    eq(run(["tea", "bread", "tea", ""]).lines, ["- bread", "- tea"], "tea, bread, tea")
    eq(run(["milk", "eggs", "apples", "milk", "eggs", ""]).lines, ["- apples", "- eggs", "- milk"], "5 things")


def test_empty():
    "An empty list prints nothing | Eine leere Liste gibt nichts aus"
    eq(run([""]).out.strip(), "", "only an empty line")
