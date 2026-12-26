import re
from dataclasses import dataclass
from enum import Enum


class Kind(Enum):
    NUMBER = "number"
    NAME = "name"
    OPERATOR = "operator"
    LEFT = "("
    RIGHT = ")"


@dataclass
class Token:
    kind: Kind
    text: str
    position: int


class LexError(Exception):
    """A character that does not belong to the language."""

    def __init__(self, message, position):
        super().__init__(message)
        self.position = position


SKIP = re.compile(r"\s+|#[^\n]*")
PATTERN = re.compile(r"""
    (?P<NUMBER>\d+(?:\.\d+)?)
  | (?P<NAME>[A-Za-z_]\w*)
  | (?P<OPERATOR>\*\*|[-+*/=])
  | (?P<LEFT>\()
  | (?P<RIGHT>\))
""", re.VERBOSE)


def tokenize(text: str) -> list[Token]:
    """Cut a text into tokens."""
    tokens = []
    position = 0
    while position < len(text):
        skipped = SKIP.match(text, position)
        if skipped:
            position = skipped.end()
            continue
        match = PATTERN.match(text, position)
        if match is None:
            raise LexError(f"unexpected {text[position]!r} at position {position}", position)
        tokens.append(Token(Kind[match.lastgroup], match.group(), position))
        position = match.end()
    return tokens


if __name__ == "__main__":
    for token in tokenize("2 * (x + 10.5)"):
        print(token)
