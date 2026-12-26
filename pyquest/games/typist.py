"""The typing test without any drawing: the texts, what was typed, and the speed.

A text is a list of units. A unit is everything between two gaps: a word, or a piece of code such as
"range(10):". A space ends a unit; in code the last unit of a line ends with Enter.
"""

import functools
import random
import re
from dataclasses import dataclass

from pyquest import settings

EXTRA = 8  # so many letters too many are kept, then the word is full
RECORD_ACCURACY = 75  # percent; hammering on the keys at random is no record


@dataclass
class Unit:
    text: str
    end: str = " "  # the key that ends it: " ", "\n", or "" for the last unit of a text
    lead: str = ""  # what stands before it and is not typed: indentation and empty lines


# --- the texts ----------------------------------------------------------------------
@functools.cache
def word_list(language: str) -> tuple[str, ...]:
    path = settings.CONTENT_DIR / "typing" / f"words_{language}.txt"
    return tuple(path.read_text(encoding="utf-8").split())


@functools.cache
def snippets() -> tuple[str, ...]:
    """Short Python programs, separated by lines with ---."""
    text = (settings.CONTENT_DIR / "typing" / "python.txt").read_text(encoding="utf-8")
    return tuple(part.strip("\n") for part in re.split(r"(?m)^---\n", text) if part.strip())


class Words:
    """An endless stream of random words, on request with punctuation and numbers."""

    def __init__(self, language: str, seed: int, punctuation: bool = False, numbers: bool = False):
        self.words, self.dice = word_list(language), random.Random(seed)
        self.punctuation, self.numbers = punctuation, numbers
        self.recent, self.starts = [], True  # starts: the next word begins a sentence

    def word(self) -> str:
        if self.numbers and self.dice.random() < 0.12:
            return str(self.dice.randrange(10 ** self.dice.randint(1, 4)))
        word = self.dice.choice(self.words)
        while word in self.recent:
            word = self.dice.choice(self.words)
        self.recent = [*self.recent[-2:], word]
        return word

    def dressed(self) -> str:
        """The next word with a capital, a comma, quotes or the end of a sentence."""
        word, luck = self.word(), self.dice.random()
        if self.starts:
            word, self.starts = word[0].upper() + word[1:], False
            return word
        for limit, mark in ((0.09, "."), (0.11, "?"), (0.13, "!")):
            if luck < limit:
                self.starts = True
                return word + mark
        for limit, form in ((0.23, "{},"), (0.26, '"{}"'), (0.28, "({})"), (0.30, "{}:"), (0.31, "{};")):
            if luck < limit:
                return form.format(word)
        return word

    def take(self, count: int) -> list[Unit]:
        return [Unit(self.dressed() if self.punctuation else self.word()) for _ in range(count)]


def code_units(code: str) -> list[Unit]:
    units = []
    for gap, text in re.findall(r"(\s*)(\S+)", code):
        if units:
            units[-1].end = gap[0]
        units.append(Unit(text, "", gap[1:]))
    return units


class Snippets:
    """Whole Python programs, one after the other, in a new order every time."""

    def __init__(self, seed: int):
        self.dice, self.waiting = random.Random(seed), []

    def take(self, count: int) -> list[Unit]:
        """At least count units. A program is never cut off."""
        units = []
        while len(units) < count:
            if not self.waiting:
                self.waiting = list(snippets())
                self.dice.shuffle(self.waiting)
            program = code_units(self.waiting.pop())
            program[0].lead = "\n" if units else ""
            program[-1].end = "\n"
            units += program
        return units


# --- the test -----------------------------------------------------------------------
class Typist:
    """One test. It ends after a number of seconds, or when the whole text is typed."""

    def __init__(self, source, words: int = 0, seconds: int = 0, strict: bool = False):
        self.strict = strict  # a wrong letter is counted, but not accepted
        self.source, self.words, self.seconds = source, words, seconds
        self.units = source.take(words or 80)
        if words:
            self.units[-1].end = ""
        elif self.units and isinstance(source, Snippets):
            self.units[-1].end = "\n"
        self.typed = [""]
        self.time, self.started, self.over = 0.0, False, False
        self.good_keys = self.bad_keys = 0
        self.samples = []  # for every full second: (speed so far, speed in this second, mistakes in it)
        self.marks = (0, 0)  # keys and mistakes at the last full second

    @property
    def index(self) -> int:
        return len(self.typed) - 1

    @property
    def unit(self) -> Unit:
        return self.units[self.index]

    def right(self, number: int) -> bool:
        return self.typed[number] == self.units[number].text

    # --- keys -----------------------------------------------------------------
    def type(self, char: str) -> bool:
        """One key. Returns whether it was the right one."""
        if self.over:
            return False
        if char in " \n":
            return self.finish_unit(char)
        self.started = True
        place, text = len(self.typed[-1]), self.unit.text
        correct = place < len(text) and text[place] == char
        if place < len(text) + EXTRA and (correct or not self.strict):
            self.typed[-1] += char
        self.count(correct)
        if self.index == len(self.units) - 1 and self.words and self.right(self.index):
            self.end()
        return correct

    def count(self, correct: bool) -> None:
        if correct:
            self.good_keys += 1
        else:
            self.bad_keys += 1

    def finish_unit(self, char: str) -> bool:
        if not self.typed[-1]:
            return False  # a second space, or Enter before the first letter: nothing happens
        last = self.index == len(self.units) - 1
        if self.strict and not self.right(self.index):
            self.count(False)
            return False
        if not last and char != self.unit.end:
            self.count(False)  # space at the end of a line of code, or Enter in the middle of one
            return False
        correct = self.right(self.index)
        self.count(correct)
        if last and self.words:
            self.end()
        else:
            self.typed.append("")
            if len(self.units) - self.index < 60 and not self.words:
                more = self.source.take(60)
                if isinstance(self.source, Snippets):
                    more[0].lead = "\n"
                self.units += more
        return correct

    def backspace(self, word: bool = False) -> None:
        """Delete a letter or a whole word. Only a wrong word can be opened again."""
        if self.over:
            return
        if self.typed[-1]:
            self.typed[-1] = "" if word else self.typed[-1][:-1]
        elif self.index and not self.right(self.index - 1):
            self.typed.pop()
            if word:
                self.typed[-1] = ""

    # --- time -----------------------------------------------------------------
    def update(self, dt: float) -> None:
        if not self.started or self.over:
            return
        self.time += dt
        if self.seconds:
            self.time = min(self.time, self.seconds)
        while len(self.samples) < int(self.time + 1e-6):
            self.sample(1.0)
        if self.seconds and self.time >= self.seconds:
            self.over = True

    def sample(self, length: float) -> None:
        keys, bad = self.good_keys + self.bad_keys, self.bad_keys
        burst = (keys - self.marks[0]) / 5 / (length / 60)
        self.samples.append((self.wpm, burst, bad - self.marks[1]))
        self.marks = (keys, bad)

    def end(self) -> None:
        self.over = True
        rest = self.time - len(self.samples)
        if rest > 0.3 or not self.samples:
            self.sample(max(rest, 0.3))

    # --- the result -------------------------------------------------------------
    @property
    def minutes(self) -> float:
        return max(self.time, 0.5) / 60

    @property
    def wpm(self) -> float:
        """Words per minute. A word is five keys, and only right words count, with their spaces."""
        keys = sum(
            len(unit.text) + bool(unit.end)
            for number, unit in enumerate(self.units[: self.index])
            if self.right(number)
        )
        if self.unit.text.startswith(self.typed[-1]):
            keys += len(self.typed[-1])
        return keys / 5 / self.minutes

    @property
    def raw(self) -> float:
        """The speed of all keys, right or wrong."""
        return (self.good_keys + self.bad_keys) / 5 / self.minutes

    @property
    def accuracy(self) -> float:
        keys = self.good_keys + self.bad_keys
        return 100 * self.good_keys / keys if keys else 100.0

    def letters(self) -> tuple[int, int, int, int]:
        """The letters of the finished text: right, wrong, too many, left out."""
        right = wrong = extra = missed = 0
        for number, typed in enumerate(self.typed):
            text = self.units[number].text
            same = sum(a == b for a, b in zip(typed, text, strict=False))
            right += same
            wrong += min(len(typed), len(text)) - same
            extra += max(0, len(typed) - len(text))
            if number < self.index:
                missed += max(0, len(text) - len(typed))
        return right, wrong, extra, missed
