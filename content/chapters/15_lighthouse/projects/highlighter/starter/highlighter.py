# Syntax highlighter
import io
import tokenize


def highlight(code: str) -> list:
    """All coloured pieces of the code as (row, start, end, kind)."""
    pieces = []
    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        if token.type == tokenize.NUMBER:
            row, start = token.start
            pieces.append((row, start, token.end[1], "number"))
    return pieces


if __name__ == "__main__":
    for piece in highlight("x = 5"):
        print(piece)
