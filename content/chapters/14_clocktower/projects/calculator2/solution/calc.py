from lexer import Kind, tokenize
from nodes import BinOp, Name, Number


class ParseError(Exception):
    """The expression is not valid."""


class Parser:
    """Recursive descent: one method per grammar rule."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def peek(self):
        """The next token, or None at the end. It is not used up."""
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def advance(self):
        """Use the next token up."""
        token = self.peek()
        if token is None:
            raise ParseError("the expression ends too early")
        self.position += 1
        return token

    def sees(self, *operators):
        token = self.peek()
        return token is not None and token.kind is Kind.OPERATOR and token.text in operators

    def sum(self):
        left = self.product()
        while self.sees("+", "-"):
            operator = self.advance().text
            left = BinOp(left, operator, self.product())
        return left

    def product(self):
        left = self.factor()
        while self.sees("*", "/"):
            operator = self.advance().text
            left = BinOp(left, operator, self.factor())
        return left

    def factor(self):
        if self.sees("-"):
            self.advance()
            return BinOp(Number(0), "-", self.factor())
        token = self.advance()
        if token.kind is Kind.NUMBER:
            return Number(float(token.text))
        if token.kind is Kind.NAME:
            return Name(token.text)
        if token.kind is Kind.LEFT:
            inside = self.sum()
            if self.advance().kind is not Kind.RIGHT:
                raise ParseError("a closing bracket is missing")
            return inside
        raise ParseError(f"unexpected {token.text!r} at position {token.position}")


def parse_tokens(tokens):
    parser = Parser(tokens)
    tree = parser.sum()
    left_over = parser.peek()
    if left_over is not None:
        raise ParseError(f"unexpected {left_over.text!r} at position {left_over.position}")
    return tree


def parse(text):
    """The syntax tree of an expression."""
    return parse_tokens(tokenize(text))


def evaluate(node, variables=None):
    """The value of a tree."""
    match node:
        case Number(value):
            return value
        case Name(name):
            if variables is None or name not in variables:
                raise ParseError(f"unknown name {name}")
            return variables[name]
        case BinOp(left, operator, right):
            a, b = evaluate(left, variables), evaluate(right, variables)
            if operator == "+":
                return a + b
            if operator == "-":
                return a - b
            if operator == "*":
                return a * b
            return a / b


def calculate(text, variables=None):
    """Work out an expression, or store a value with name = expression."""
    tokens = tokenize(text)
    if len(tokens) > 2 and tokens[0].kind is Kind.NAME and tokens[1].text == "=" and variables is not None:
        variables[tokens[0].text] = evaluate(parse_tokens(tokens[2:]), variables)
        return variables[tokens[0].text]
    return evaluate(parse_tokens(tokens), variables)


def main():
    variables = {}
    while text := input("> "):
        try:
            print(calculate(text, variables))
        except (ParseError, ZeroDivisionError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
