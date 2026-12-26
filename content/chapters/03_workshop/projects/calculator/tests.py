from pq import ok, run


def check(first, operator, second, want):
    numbers = run([first, operator, second]).numbers
    got = numbers[-1] if numbers else None
    ok(
        got is not None and abs(got - want) < 1e-6,
        f"{first} {operator} {second}: expected {want}, got {got}.",
        f"{first} {operator} {second}: erwartet {want}, bekommen {got}.",
    )


def test_plus_minus():
    "Plus and minus | Plus und Minus"
    check("7", "+", "5", 12)
    check("7", "-", "9", -2)


def test_times_divided():
    "Times and divided | Mal und Geteilt"
    check("2.5", "*", "4", 10)
    check("9", "/", "4", 2.25)


def test_zero():
    "Dividing by zero gives a message | Teilen durch null gibt eine Meldung"
    out = run(["5", "/", "0"]).out.lower()
    ok("zero" in out, "The message must contain the word zero.", "Die Meldung muss das Wort zero enthalten.")
    check("0", "/", "5", 0)


def test_unknown():
    "An unknown operator gives a message | Unbekanntes Zeichen gibt eine Meldung"
    out = run(["5", "?", "2"]).out.lower()
    ok(
        "unknown" in out,
        "The message must contain the word unknown.",
        "Die Meldung muss das Wort unknown enthalten.",
    )
