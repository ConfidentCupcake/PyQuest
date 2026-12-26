import sys

from pq import eq, get, load, ok, source

PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_small():
    "is_prime() for 0 to 30 | is_prime() für 0 bis 30"
    f = get("primes", "is_prime")
    for n in range(31):
        eq(f(n), n in PRIMES, f"is_prime({n})")


def test_large():
    "is_prime() for large numbers | is_prime() für große Zahlen"
    f = get("primes", "is_prime")
    eq(f(1_000_003), True, "is_prime(1_000_003)")
    eq(f(1_018_081), False, "is_prime(1_018_081), which is 1009 * 1009")
    eq(f(10_000_000_019), True, "is_prime(10_000_000_019)")


def test_list():
    "primes_up_to() | primes_up_to()"
    f = get("primes", "primes_up_to")
    eq(f(29), PRIMES, "primes_up_to(29)")
    eq(f(1), [], "primes_up_to(1)")
    eq(f(2), [2], "primes_up_to(2)")


def failures(function):
    """Run the player's tests, optionally with another is_prime. Returns the names that fail."""
    primes = load("primes")
    if function:
        primes.is_prime = function
    space = {"__name__": "player_tests"}
    sys.modules["primes"] = primes
    exec(compile(source("test_primes.py"), "test_primes.py", "exec"), space)
    tests = [(n, f) for n, f in space.items() if n.startswith("test") and callable(f)]
    ok(
        len(tests) >= 3,
        f"There are {len(tests)} test functions. Write at least 3.",
        f"Es gibt {len(tests)} Testfunktionen. Schreib mindestens 3.",
    )
    failed = []
    for name, test in tests:
        try:
            test()
        except Exception:
            failed.append(name)
    return failed


def test_own_tests():
    "Your tests pass | Deine Tests bestehen"
    failed = failures(None)
    ok(
        not failed,
        f"These tests fail: {', '.join(failed)}",
        f"Diese Tests schlagen fehl: {', '.join(failed)}",
    )


def test_catch():
    "Your tests catch wrong versions | Deine Tests fangen falsche Versionen"

    def real(n):
        return n > 1 and all(n % d for d in range(2, int(n**0.5) + 1))

    broken = [
        (lambda n: n == 1 or real(n), "1 is prime", "1 sei prim"),
        (lambda n: n != 2 and real(n), "2 is not prime", "2 sei nicht prim"),
        (lambda n: n in (9, 25, 49) or real(n), "9 and 25 are prime", "9 und 25 seien prim"),
        (lambda n: n in (0, 1) or real(n), "0 and 1 are prime", "0 und 1 seien prim"),
        (lambda n: True, "every number is prime", "jede Zahl sei prim"),
    ]
    for function, en, de in broken:
        ok(
            failures(function),
            f"Your tests do not notice a version that says {en}.",
            f"Deine Tests merken nicht, wenn eine Version sagt, {de}.",
        )
