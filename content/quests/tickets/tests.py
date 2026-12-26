from pq import near, run


def price(age, rides):
    found = run([str(age), str(rides)]).numbers
    return found[-1] if found else None


def test_adults():
    "Adults pay 3 for each ride | Erwachsene zahlen 3 pro Fahrt"
    near(price(30, 4), 12, "30, 4")
    near(price(18, 1), 3, "18, 1")


def test_half():
    "Half price | Halber Preis"
    near(price(12, 3), 4.5, "12, 3")
    near(price(65, 2), 3, "65, 2")
    near(price(6, 2), 3, "6, 2")


def test_free():
    "Small children are free | Kleine Kinder zahlen nichts"
    near(price(5, 3), 0, "5, 3")
    near(price(5, 12), 0, "5, 12")


def test_many():
    "The discount for many rides | Der Rabatt für viele Fahrten"
    near(price(40, 10), 25, "40, 10")
    near(price(70, 10), 10, "70, 10")
