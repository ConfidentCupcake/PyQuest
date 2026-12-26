from pq import ok, run


def check(weight, height, want):
    result = run([weight, height])
    last = result.numbers[-1] if result.numbers else None
    ok(
        last == want,
        f"For {weight} kg and {height} m: expected {want}, got {last}.",
        f"Bei {weight} kg und {height} m: erwartet {want}, bekommen {last}.",
    )


def test_normal():
    "70 kg and 1.75 m | 70 kg und 1.75 m"
    check("70", "1.75", 22.9)


def test_decimals():
    "Decimals in the weight | Kommazahl beim Gewicht"
    check("82.5", "1.8", 25.5)


def test_round():
    "Always one decimal place | Immer eine Nachkommastelle"
    check("50", "1.6", 19.5)
    check("45", "1.5", 20.0)
