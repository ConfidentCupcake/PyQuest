from pq import eq, run


def answer(end):
    lines = run([str(end)]).out.replace("Up to:", "").split()
    return lines[-end:]


def test_five():
    "Up to 5 | Bis 5"
    eq(answer(5), ["1", "2", "Fizz", "4", "Buzz"], "1 .. 5")


def test_fifteen():
    "Up to 16, with FizzBuzz | Bis 16, mit FizzBuzz"
    eq(answer(16)[-3:], ["14", "FizzBuzz", "16"], "14 .. 16")
