from pq import eq, get


def test_orders():
    "Orders, shares and the total | Bestellungen, Anteile und die Summe"
    table = get("main", "Table")()
    eq(table.total(), 0, "total() of an empty table")
    table.order("Ann", 350)
    table.order("Ben", 200)
    table.order("Ann", 50)
    eq(table.share("Ann"), 400, 'share("Ann")')
    eq(table.share("Cem"), 0, 'share("Cem")')
    eq(table.total(), 600, "total()")


def test_split():
    "split() is fair | split() ist fair"
    table = get("main", "Table")()
    table.order("Ann", 100)
    eq(table.split(3), [34, 33, 33], "100 cents, split(3)")
    eq(table.split(4), [25, 25, 25, 25], "100 cents, split(4)")
    table.order("Ben", 1)
    eq(table.split(3), [34, 34, 33], "101 cents, split(3)")


def test_two_tables():
    "Every table is on its own | Jeder Tisch steht für sich"
    make = get("main", "Table")
    first, second = make(), make()
    first.order("Ann", 5)
    eq(second.total(), 0, "total() of the second table")
