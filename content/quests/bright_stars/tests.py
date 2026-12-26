from pq import eq, get


def test_bright():
    "The bright ones, the brightest first | Die hellen, der hellste zuerst"
    bright = get("main", "bright")
    eq(bright({"Vega": [8, 10], "Dim": [2], "Lost": []}), ["Vega"], "one bright star")
    eq(bright({"A": [6], "B": [9, 9], "C": [1, 1, 1]}), ["B", "A"], "two bright stars")


def test_average_of_everything():
    "All measurements count, not the averages of the stars | Alle Messwerte zählen, nicht die Durchschnitte der Sterne"
    eq(get("main", "bright")({"A": [10], "B": [5], "C": [1, 1, 1, 1]}), ["A", "B"], "many small ones")


def test_empty():
    "An empty sky | Ein leerer Himmel"
    bright = get("main", "bright")
    eq(bright({}), [], "bright({})")
    eq(bright({"Lost": []}), [], "only a star without measurements")
