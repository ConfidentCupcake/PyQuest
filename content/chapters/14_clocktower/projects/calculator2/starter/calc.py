# Calculator 2.0
from lexer import tokenize


class ParseError(Exception):
    """The expression is not valid."""


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def peek(self):
        """The next token, or None at the end. It is not used up."""


def calculate(text):
    print(tokenize(text))
    return 0


if __name__ == "__main__":
    print(calculate("2 * (3 + 4.5)"))
