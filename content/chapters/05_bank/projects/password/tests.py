import re

from pq import ok, run, source


def password(*answers):
    lines = run(answers).lines
    ok(lines, "The program printed nothing.", "Das Programm hat nichts ausgegeben.")
    return lines[-1].split("? ")[-1].split(": ")[-1].strip()


def counts(text):
    return (
        sum(c.isalpha() for c in text),
        sum(c.isdigit() for c in text),
        sum(c in "!#$%&*+?" for c in text),
    )


def test_counts():
    "The right number of each kind | Die richtige Anzahl jeder Sorte"
    for want in ((8, 3, 2), (4, 0, 1), (0, 6, 0)):
        text = password(*want)
        ok(
            counts(text) == want and len(text) == sum(want),
            f"{want} asked for, but '{text}' has {counts(text)} letters, digits and symbols.",
            f"Gefragt war {want}, aber '{text}' hat {counts(text)} Buchstaben, Ziffern und Sonderzeichen.",
        )


def test_again():
    "Wrong input is asked again | Falsche Eingaben werden neu gefragt"
    text = password("many", "5", "x", "2", "", "1")
    ok(
        counts(text) == (5, 2, 1),
        "After wrong answers the password was not right.",
        "Nach falschen Antworten stimmte das Passwort nicht.",
    )


def test_mixed():
    "Mixed, and different every time | Gemischt und jedes Mal anders"
    found = [password(6, 6, 0) for _ in range(5)]
    ok(len(set(found)) > 1, "Every password was the same.", "Alle Passwörter waren gleich.")
    ok(
        any(not re.fullmatch(r"[a-zA-Z]+\d+", p) for p in found),
        "The letters always come first. Mix the characters.",
        "Die Buchstaben stehen immer vorn. Misch die Zeichen.",
    )


def test_secrets():
    "Uses secrets | Benutzt secrets"
    ok(
        "secrets." in source() and not re.search(r"^\s*(import random|from random)", source(), re.M),
        "Take the random characters from secrets, not from random.",
        "Hol die zufälligen Zeichen aus secrets, nicht aus random.",
    )
