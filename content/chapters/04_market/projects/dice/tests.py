import random
import re

from pq import Fail, ok, printed, source

RUNS = 20


def play(rolls=None):
    """Run the program once in this process, optionally with loaded dice."""
    old, dice = random.randint, iter(rolls or [])
    if rolls:
        random.randint = lambda a, b: next(dice)
    try:
        out = printed(exec, compile(source(), "main.py", "exec"), {"__name__": "__main__"})
    except StopIteration:
        raise Fail(
            "The program rolls more than six dice.", "Das Programm würfelt mehr als sechsmal."
        ) from None
    finally:
        random.randint = old
    found = re.findall(r"Player ([12]): \[(\d), (\d), (\d)\] = (\d+)", out)
    ok(
        [f[0] for f in found] == ["1", "2"],
        "I need the two lines 'Player 1: [a, b, c] = total' and 'Player 2: [a, b, c] = total'.",
        "Ich brauche die zwei Zeilen 'Player 1: [a, b, c] = Summe' und 'Player 2: [a, b, c] = Summe'.",
    )
    return out, [([int(n) for n in f[1:4]], int(f[4])) for f in found]


def triple(dice):
    return len(set(dice)) == 1


def test_rolls():
    "Three real dice for each player | Drei echte Würfel pro Spieler"
    seen = set()
    for _ in range(RUNS):
        _, players = play()
        for dice, _total in players:
            ok(
                all(1 <= d <= 6 for d in dice),
                f"{dice} contains an impossible roll.",
                f"{dice} enthält einen unmöglichen Wurf.",
            )
            seen.add(tuple(dice))
    ok(len(seen) > 5, "The dice are always the same.", "Die Würfel sind immer gleich.")


def test_totals():
    "The totals are right | Die Summen stimmen"
    for _ in range(RUNS):
        for dice, total in play()[1]:
            ok(
                sum(dice) == total,
                f"{dice} is {sum(dice)}, not {total}.",
                f"{dice} ergibt {sum(dice)}, nicht {total}.",
            )


def test_winner():
    "The right winner, also for a draw | Der richtige Gewinner, auch bei Gleichstand"
    for _ in range(RUNS * 3):
        out, ((d1, t1), (d2, t2)) = play()
        if triple(d1) or triple(d2):
            continue
        want = "Draw" if t1 == t2 else f"Winner: Player {1 if t1 > t2 else 2}"
        ok(want in out, f"{t1} against {t2}: expected '{want}'.", f"{t1} gegen {t2}: erwartet '{want}'.")


def test_draw():
    "A draw is announced | Ein Unentschieden wird gemeldet"
    if "randint" not in source():
        return
    out, players = play_loaded([1, 2, 6, 2, 3, 4])
    if players[0][1] == players[1][1]:
        ok(
            "Draw" in out and "Winner" not in out,
            "9 against 9 must print Draw.",
            "9 gegen 9 muss Draw ausgeben.",
        )


def play_loaded(rolls):
    return play(rolls)


def stretch_triple():
    "Three equal dice win | Drei gleiche Würfel gewinnen"
    out, players = play([1, 1, 1, 6, 6, 5])
    ok(
        players[0][0] == [1, 1, 1] and "Winner: Player 1" in out,
        "[1, 1, 1] must beat [6, 6, 5].",
        "[1, 1, 1] muss [6, 6, 5] schlagen.",
    )
