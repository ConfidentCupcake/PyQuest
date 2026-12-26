import contextlib
import io
import time

from pq import eq, get, ok, raises


def call(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue().strip()


def sample():
    def join(a, b="x"):
        """Join two texts."""
        time.sleep(0.05)
        return a + b

    return join


def test_timer():
    "@timer prints name and time | @timer gibt Name und Zeit aus"
    result, out = call(get("tools", "timer")(sample()), "a", b="b")
    eq(result, "ab", "the result / das Ergebnis")
    ok(
        "join" in out and any(c.isdigit() for c in out),
        f"The line must show the name and the seconds, but it is {out!r}.",
        f"Die Zeile muss Name und Sekunden zeigen, sie lautet aber {out!r}.",
    )


def test_log():
    "@log_calls prints the call | @log_calls gibt den Aufruf aus"
    logged = get("tools", "log_calls")(sample())
    eq(call(logged, "a", b="b"), ("ab", "join('a', b='b') -> 'ab'"), "result and line / Ergebnis und Zeile")
    eq(call(logged, "a"), ("ax", "join('a') -> 'ax'"), "result and line / Ergebnis und Zeile")


def test_names():
    "Name and docstring stay | Name und Docstring bleiben"
    for tool in get("tools", "timer", "log_calls"):
        eq(tool(sample()).__name__, "join", f"@{tool.__name__}: __name__")
        eq(tool(sample()).__doc__, "Join two texts.", f"@{tool.__name__}: __doc__")


def test_with():
    "Timer measures a block | Timer misst einen Block"
    with get("tools", "Timer")() as watch:
        time.sleep(0.1)
    ok(watch is not None, "__enter__ must return self.", "__enter__ muss self zurückgeben.")
    ok(
        0.08 < watch.seconds < 0.6,
        f"The block took about 0.1 s, but Timer says {watch.seconds}.",
        f"Der Block dauerte etwa 0.1 s, Timer sagt aber {watch.seconds}.",
    )


def test_with_error():
    "Timer also stops after an error | Timer hält auch nach einem Fehler an"
    watch = get("tools", "Timer")()

    def block():
        with watch:
            time.sleep(0.05)
            raise KeyError("broken")

    raises(KeyError, block)
    ok(
        0.03 < watch.seconds < 0.6,
        "seconds was not set after the error.",
        "Nach dem Fehler war seconds nicht gesetzt.",
    )


def stretch_retry():
    "@retry(times) | @retry(times)"
    retry, tries = get("tools", "retry"), []

    @retry(3)
    def shaky(limit):
        tries.append(1)
        if len(tries) < limit:
            raise ValueError("not yet")
        return "done"

    eq(shaky(3), "done", "the third attempt / der dritte Versuch")
    tries.clear()
    raises(ValueError, shaky, 9)
    eq(len(tries), 3, "attempts / Versuche")
