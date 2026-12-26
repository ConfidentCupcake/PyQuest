import builtins
import io
import keyword
import tokenize

KINDS = {
    tokenize.NUMBER: "number",
    tokenize.STRING: "string",
    tokenize.COMMENT: "comment",
    tokenize.OP: "operator",
}


def kind_of(token, before):
    """The kind of a token, or None for invisible ones. before holds the texts of the last two tokens."""
    if tokenize.tok_name[token.type].startswith(("FSTRING", "TSTRING")):
        return "string"
    if token.type != tokenize.NAME:
        return KINDS.get(token.type)
    if before[1] in ("def", "class"):
        return "def"
    if before[1] == "@" and before[0] == "":
        return "decorator"
    if keyword.iskeyword(token.string):
        return "keyword"
    if hasattr(builtins, token.string) and before[1] != ".":
        return "builtin"
    return "plain"


def split(token, kind, lines):
    """One piece per line of a token."""
    (first_row, start), (last_row, end) = token.start, token.end
    for row in range(first_row, last_row + 1):
        left = start if row == first_row else 0
        right = end if row == last_row else len(lines[row - 1])
        if right > left:
            yield row, left, right, kind


def highlight(code: str) -> list:
    """All coloured pieces of the code as (row, start, end, kind)."""
    pieces = []
    lines = code.split("\n")
    before = ["", ""]
    try:
        for token in tokenize.generate_tokens(io.StringIO(code).readline):
            kind = kind_of(token, before)
            if token.string == "@" and before[1] == "":
                kind = "decorator"
            if kind:
                pieces.extend(split(token, kind, lines))
            before = [before[1], token.string.strip()]
    except (tokenize.TokenError, SyntaxError):
        pass            # the code is still being typed, so keep what is there
    return pieces


if __name__ == "__main__":
    for piece in highlight("x = 5"):
        print(piece)
