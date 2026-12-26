from pq import eq, get, raises


def test_remember():
    "remember | remember"
    calls = []

    @get("main", "remember")
    def double(n):
        calls.append(n)
        return n * 2

    eq([double(2), double(2), double(3)], [4, 4, 6], "the answers")
    eq(calls, [2, 3], "the real calls")
    eq(double.__name__, "double", "double.__name__")


def test_none():
    "Remembers None as well | Merkt sich auch None"
    calls = []

    @get("main", "remember")
    def nothing(n):
        calls.append(n)

    nothing(1), nothing(1)
    eq(len(calls), 1, "the real calls")


def test_retry():
    "retry | retry"
    calls = []

    @get("main", "retry")(3)
    def shaky(limit):
        calls.append(1)
        if len(calls) < limit:
            raise ValueError("again")
        return "done"

    eq(shaky(3), "done", "shaky(3)")
    calls.clear()
    raises(ValueError, shaky, 9)
    eq(len(calls), 3, "the attempts")
