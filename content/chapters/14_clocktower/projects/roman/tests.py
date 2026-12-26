from pq import eq, get

PAIRS = ((1, "I"), (3, "III"), (4, "IV"), (9, "IX"), (14, "XIV"), (40, "XL"), (1994, "MCMXCIV"))


def test_to():
    "to_roman() | to_roman()"
    to_roman = get("main", "to_roman")
    for number, text in PAIRS:
        eq(to_roman(number), text, f"to_roman({number})")


def test_from():
    "from_roman() | from_roman()"
    from_roman = get("main", "from_roman")
    for number, text in PAIRS:
        eq(from_roman(text), number, f'from_roman("{text}")')


def test_round_trip():
    "There and back again | Hin und zurück"
    to_roman, from_roman = get("main", "to_roman", "from_roman")
    wrong = [n for n in range(1, 4000) if from_roman(to_roman(n)) != n]
    eq(wrong[:3], [], "numbers that do not come back")
