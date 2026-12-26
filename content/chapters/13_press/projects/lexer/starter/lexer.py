# Lexer
from dataclasses import dataclass
from enum import Enum


class Kind(Enum):
    NUMBER = "number"


@dataclass
class Token:
    kind: Kind
    text: str
    position: int


def tokenize(text: str) -> list[Token]:
    """Cut a text into tokens."""
    return []


if __name__ == "__main__":
    for token in tokenize("2 * (x + 10.5)"):
        print(token)
