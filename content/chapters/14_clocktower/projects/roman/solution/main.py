SIGNS = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
]
VALUES = {sign: value for value, sign in SIGNS if len(sign) == 1}


def to_roman(n):
    """The Roman number for 1 to 3999."""
    text = ""
    for value, sign in SIGNS:
        text += sign * (n // value)
        n %= value
    return text


def from_roman(text):
    """The value of a Roman number."""
    numbers = [VALUES[sign] for sign in text]
    total = 0
    for number, after in zip(numbers, numbers[1:] + [0]):
        total += -number if number < after else number
    return total
