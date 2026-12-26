from pq import eq, get, raises

FULL = {"beans": 100, "water": 1000, "milk": 500, "sugar": 30, "money": 0}


def new():
    return get("machine", "CoffeeMachine")()


def errors():
    import parts

    return parts


def test_drinks():
    "Three drinks on the menu | Drei Getränke auf der Karte"
    menu = get("drinks", "MENU")
    found = {d.name: (d.price, d.beans, d.water, d.milk, d.sugar) for d in menu}
    eq(
        found,
        {
            "espresso": (150, 18, 50, 0, 0),
            "latte": (250, 24, 200, 150, 5),
            "cappuccino": (300, 24, 250, 100, 5),
        },
        "MENU",
    )


def test_order():
    "order() sells and gives change | order() verkauft und gibt Wechselgeld"
    machine = new()
    eq(machine.report(), FULL, "report() of a new machine / einer neuen Maschine")
    eq(machine.order("latte", 300), 50, 'order("latte", 300)')
    eq(machine.report(), {"beans": 76, "water": 800, "milk": 350, "sugar": 25, "money": 250}, "report()")
    eq(machine.order("espresso", 150), 0, 'order("espresso", 150)')


def test_money():
    "Too little money changes nothing | Zu wenig Geld ändert nichts"
    machine = new()
    parts = errors()
    raises(parts.NotEnoughMoney, machine.order, "latte", 249)
    eq(machine.report(), FULL, "report()")


def test_stock():
    "OutOfStock changes nothing | OutOfStock ändert nichts"
    machine = new()
    parts = errors()
    for _ in range(3):
        machine.order("latte", 250)
    before = machine.report()
    raises(parts.OutOfStock, machine.order, "latte", 250)
    eq(machine.report(), before, "report()")
    eq(machine.order("espresso", 200), 50, 'order("espresso", 200)')


def test_unknown():
    "An unknown drink is a ValueError | Ein unbekanntes Getränk ist ein ValueError"
    raises(ValueError, new().order, "soup", 500)


def test_refill():
    "refill() keeps the money | refill() behält das Geld"
    machine = new()
    machine.order("cappuccino", 300)
    machine.refill()
    eq(machine.report(), {**FULL, "money": 300}, "report()")


def test_two():
    "Two machines are independent | Zwei Maschinen sind unabhängig"
    first, second = new(), new()
    first.order("latte", 250)
    eq(second.report(), FULL, "second.report()")
