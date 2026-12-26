"""Tasks without an end for three games. They are made by chance and get harder with every stage."""

import ast
import random

from pyquest.games.rules import Slices, Sorter, Unending, Weight, evaluate

VALUES = (
    ("7", "42", "3.5", "0.1", "'tea'", "'x'", "True", "False", "12", "9.75", "'no'"),
    ("-3", "-0.5", "'12'", "'True'", "0", "0.0", "100.0", "'3.5'", "'-1'", "1000"),
    ("1e3", "'1e3'", "''", "' '", "-0.0", "1_000", "'False'", "2.", ".5", "'0'", "'None'"),
)


def value(dice: random.Random, stage: int) -> str:
    """A value for the Type Sorter. All four types stay equally likely."""
    kind = dice.choice(("int", "float", "str", "bool"))
    known = [v for group in VALUES[:stage] for v in group if Sorter.type_of(v) == kind]
    if stage > 1 and kind == "int" and dice.random() < 0.4:
        return str(dice.randint(-99, 999))
    return dice.choice(known)


def expression(dice: random.Random, stage: int) -> str:
    """An expression for the Weight Rack: more than 0, at most 60, and halves at the finest."""
    signs = {1: "+-*", 2: "+-*/", 3: ("+", "-", "*", "/", "//", "%")}.get(
        stage, ("+", "-", "*", "//", "%", "**")
    )
    while True:
        numbers = [dice.randint(2, 12 if stage < 3 else 20) for _ in range(min(4, 2 + stage // 2))]
        parts = [str(numbers[0])]
        for number in numbers[1:]:
            sign = dice.choice([s for s in signs if s != "**" or "**" not in parts])  # no towers of powers
            parts += [sign, str(dice.randint(2, 3) if sign == "**" else number)]
        if stage > 2 and len(parts) > 3 and dice.random() < 0.5:
            place = dice.choice(range(0, len(parts) - 2, 2))
            parts[place], parts[place + 2] = f"({parts[place]}", f"{parts[place + 2]})"
        text = " ".join(parts)
        try:
            result = evaluate(ast.parse(text, mode="eval"))
        except (ZeroDivisionError, OverflowError):
            continue
        if 0 < result <= 60 and result * 2 == int(result * 2):
            return text


def cut(dice: random.Random, stage: int) -> dict:
    """Crates and an index or slice for the Slice Shooter. At least one crate is always hit."""
    count = dice.randint(5, 6 + min(3, stage))
    data = "".join(dice.sample("abcdefghijkmnoprstuw", count)) if dice.random() < 0.3 else None
    data = data or [n * 10 for n in dice.sample(range(1, 10), count)]
    while True:
        a, b = sorted(dice.sample(range(count + 1), 2))
        shapes = [f"{a}:{b}", str(min(a, count - 1))]
        if stage > 1:
            shapes = [f"{a}:{b}", f":{b}", f"{a}:", str(-1 - a % count), f"-{max(1, b)}:"]
        if stage > 2:
            shapes += [f"{a}:-1", f"::{dice.randint(2, 3)}", f"{a}::2"]
        if stage > 3:
            shapes += [f"-{b}:-1", f"{a}:{b}:2", "::-1", f":{b}:3"]
        task = {"data": data, "slice": dice.choice(shapes)}
        if Slices.wanted(task):
            return task


class EndlessWeight(Unending, Weight):
    """Expressions that never run out."""


class EndlessSlices(Unending, Slices):
    """Slices that never run out."""


class EndlessSorter(Sorter):
    """Values that never run out. speed is set by the stage."""

    def __init__(self, source, speed: float):
        self.source = source
        super().__init__([source(0)], 0)
        self.speed = speed

    @property
    def over(self) -> bool:
        return self.lives <= 0

    @property
    def won(self) -> bool:
        return False

    def update(self, dt: float) -> bool:
        speed = self.speed
        landed = super().update(dt)
        self.speed = speed  # only a new stage makes it faster
        if self.index == len(self.values):
            self.values.append(self.source(self.index))
        return landed
