from pq import ok, run

WORDS = ("underweight", "normal", "overweight", "obese")


def check(weight, height, want):
    out = run([weight, height]).out.lower()
    found = [w for w in WORDS if w in out]
    ok(
        found == [want],
        f"{weight} kg, {height} m: expected {want}, got {', '.join(found) or 'nothing'}.",
        f"{weight} kg, {height} m: erwartet {want}, bekommen {', '.join(found) or 'nichts'}.",
    )


def test_all():
    "All four categories | Alle vier Kategorien"
    check("50", "1.8", "underweight")
    check("70", "1.75", "normal")
    check("85", "1.75", "overweight")
    check("110", "1.75", "obese")


def test_borders():
    "The exact borders | Die genauen Grenzen"
    check("74", "2", "normal")
    check("100", "2", "overweight")
    check("120", "2", "obese")


def test_not_rounded():
    "Decides before rounding | Entscheidet vor dem Runden"
    check("99.9", "2", "normal")
    ok(
        "25.0" in run(["99.9", "2"]).out,
        "The BMI should be shown as 25.0.",
        "Der BMI soll als 25.0 erscheinen.",
    )
