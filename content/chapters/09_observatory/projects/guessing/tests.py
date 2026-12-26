import ast
import builtins
import random

from pq import Fail, eq, get, ok, printed, source


def test_tries():
    "Constants and tries_for() | Konstanten und tries_for()"
    easy, hard, tries = get("main", "EASY_TRIES", "HARD_TRIES", "tries_for")
    eq((easy, hard), (10, 5), "EASY_TRIES, HARD_TRIES")
    eq((tries("easy"), tries("hard")), (10, 5), 'tries_for("easy"), tries_for("hard")')


def test_judge():
    "judge() | judge()"
    judge = get("main", "judge")
    eq(judge(60, 50), "too high", "judge(60, 50)")
    eq(judge(49, 50), "too low", "judge(49, 50)")
    eq(judge(50, 50), "correct", "judge(50, 50)")


def play(level, guesses, secret=42):
    main = get("main", "main")
    answers, used = iter([level, *guesses]), []
    old = builtins.input, random.randint

    def fake(prompt=""):
        try:
            used.append(next(answers))
        except StopIteration:
            raise Fail("The game asks for too many guesses.", "Das Spiel fragt zu oft nach Tipps.") from None
        return used[-1]

    builtins.input, random.randint = fake, lambda a, b: secret
    try:
        return printed(main), len(used) - 1
    finally:
        builtins.input, random.randint = old


def test_win():
    "The game can be won | Man kann gewinnen"
    out, used = play("easy", ["50", "25", "42"])
    ok(
        "You win" in out and used == 3,
        "With the secret 42 and the guesses 50, 25, 42 you should win.",
        "Bei der Zahl 42 und den Tipps 50, 25, 42 sollte man gewinnen.",
    )
    ok(
        "too high" in out and "too low" in out,
        "Print the hints too high and too low.",
        "Gib die Hinweise too high und too low aus.",
    )


def test_lose():
    "The game ends after the last try | Nach dem letzten Versuch ist Schluss"
    out, used = play("hard", ["1"] * 5)
    ok(
        "You lose" in out and used == 5,
        "On hard, five wrong guesses must lose.",
        "Bei hard muss man nach fünf falschen Tipps verlieren.",
    )


def test_no_global():
    "Works without global | Kommt ohne global aus"
    ok(
        not any(isinstance(n, ast.Global) for n in ast.walk(ast.parse(source()))),
        "The final version must not use global.",
        "Die fertige Version darf kein global benutzen.",
    )
