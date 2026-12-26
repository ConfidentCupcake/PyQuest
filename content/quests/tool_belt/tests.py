from pq import eq, get


def test_belt():
    "One step after the other | Ein Schritt nach dem anderen"
    belt = get("main", "belt")
    eq(belt(str.strip, str.upper)(" hi "), "HI", "strip, upper")
    eq(belt(len, float, str)("four"), "4.0", "len, float, str")


def test_empty():
    "Without steps nothing changes | Ohne Schritte ändert sich nichts"
    eq(get("main", "belt")()(7), 7, "belt()(7)")


def test_log():
    "The log of every belt | Das Protokoll jedes Gürtels"
    belt = get("main", "belt")
    one, two = belt(abs, str), belt(abs)
    one(-3)
    one(4)
    eq(one.log, [[3, "3"], [4, "4"]], "log after two calls")
    eq(two.log, [], "log of the other belt")
