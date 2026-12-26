from pq import eq, get


def test_container():
    "len, in, for, [ ] | len, in, for, [ ]"
    chest = get("main", "Chest")("car", "ball")
    eq(len(chest), 2, "len(chest)")
    eq(("car" in chest, "doll" in chest), (True, False), '"car" in chest, "doll" in chest')
    eq([toy for toy in chest], ["car", "ball"], "for toy in chest")
    eq(chest[0], "car", "chest[0]")


def test_add():
    "+ makes a new chest | + macht eine neue Kiste"
    Chest = get("main", "Chest")
    a, b = Chest("car"), Chest("ball")
    both = a + b
    eq(list(both), ["car", "ball"], "list(a + b)")
    eq(len(a), 1, "len(a) afterwards")


def test_equal():
    "== and repr | == und repr"
    Chest = get("main", "Chest")
    eq(Chest("a", "b") == Chest("b", "a"), True, 'Chest("a", "b") == Chest("b", "a")')
    eq(Chest("a") == Chest("a", "a"), False, 'Chest("a") == Chest("a", "a")')
    eq(Chest("a") == "a", False, 'Chest("a") == "a"')
    eq(repr(Chest("car", "ball")), "Chest('car', 'ball')", "repr(chest)")
