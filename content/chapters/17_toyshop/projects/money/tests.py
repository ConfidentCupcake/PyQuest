from pq import eq, get, ok, raises


def test_text():
    "Prints as 3.50 € | Erscheint als 3.50 €"
    money = get("money", "Money")
    for cents, text in ((350, "3.50 €"), (5, "0.05 €"), (0, "0.00 €"), (120000, "1200.00 €")):
        eq(str(money(cents)), text, f"str(Money({cents}))")


def test_from_text():
    "from_text() is exact | from_text() ist genau"
    money = get("money", "Money")
    for text, cents in (
        ("3.50", 350),
        ("3", 300),
        ("3.5", 350),
        ("3,50", 350),
        ("0.29", 29),
        ("1.15", 115),
        ("19.99", 1999),
    ):
        eq(money.from_text(text).cents, cents, f'from_text("{text}").cents')


def test_compare():
    "Comparing and sorting | Vergleichen und Sortieren"
    money = get("money", "Money")
    a, b = money(100), money(250)
    ok(a == money(100) and a != b, "Equal amounts must be equal.", "Gleiche Beträge müssen gleich sein.")
    ok(
        a < b and b > a and a <= money(100) and b >= a,
        "One of < > <= >= is wrong.",
        "Eins von < > <= >= stimmt nicht.",
    )
    eq([m.cents for m in sorted([b, money(7), a])], [7, 100, 250], "sorted(...)")


def test_add():
    "Adding, subtracting, sum() | Addieren, Subtrahieren, sum()"
    money = get("money", "Money")
    a, b = money(100), money(250)
    eq(((a + b).cents, (b - a).cents), (350, 150), "a + b, b - a")
    eq((a.cents, b.cents), (100, 250), "a and b afterwards / a und b danach")
    eq(sum([a, b, b], start=money(0)).cents, 600, "sum([a, b, b], start=Money(0))")


def test_type():
    "A plain number raises TypeError | Eine einfache Zahl löst TypeError aus"
    money = get("money", "Money")
    raises(TypeError, lambda: money(100) + 5)
    raises(TypeError, lambda: money(100) - 5)
    raises(TypeError, lambda: money(100) < 5)


def test_set():
    "Equal amounts count once in a set | Gleiche Beträge zählen in einer Menge einmal"
    money = get("money", "Money")
    eq(len({money(100), money.from_text("1.00"), money(200)}), 2, "len({...})")


def stretch_split():
    "split() loses no cent | split() verliert keinen Cent"
    money = get("money", "Money")
    eq([m.cents for m in money(1000).split(3)], [334, 333, 333], "Money(1000).split(3)")
    eq([m.cents for m in money(5).split(4)], [2, 1, 1, 1], "Money(5).split(4)")
