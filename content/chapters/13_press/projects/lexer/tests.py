from pq import eq, get, need, ok


def cut(text):
    return [(t.kind.name, t.text) for t in get("lexer", "tokenize")(text)]


def test_numbers():
    "Numbers and operators | Zahlen und Operatoren"
    eq(
        cut("12 + 4.5*3"),
        [("NUMBER", "12"), ("OPERATOR", "+"), ("NUMBER", "4.5"), ("OPERATOR", "*"), ("NUMBER", "3")],
        'tokenize("12 + 4.5*3")',
    )
    eq(
        cut("8-2/1"),
        [("NUMBER", "8"), ("OPERATOR", "-"), ("NUMBER", "2"), ("OPERATOR", "/"), ("NUMBER", "1")],
        'tokenize("8-2/1")',
    )


def test_names():
    "Names and brackets | Namen und Klammern"
    eq(
        cut("price2 = (_a)"),
        [("NAME", "price2"), ("OPERATOR", "="), ("LEFT", "("), ("NAME", "_a"), ("RIGHT", ")")],
        'tokenize("price2 = (_a)")',
    )


def test_position():
    "Every token knows its position | Jedes Token kennt seine Position"
    tokens = get("lexer", "tokenize")("  ab + 10")
    eq([t.position for t in tokens], [2, 5, 7], "positions / Positionen")


def test_empty():
    "An empty text has no tokens | Ein leerer Text hat keine Tokens"
    eq(cut(""), [], 'tokenize("")')
    eq(cut("   "), [], 'tokenize("   ")')


def test_error():
    "LexError with the position | LexError mit der Position"
    import lexer

    tokenize, error = need(lexer, "tokenize"), need(lexer, "LexError")
    for text, position in (("2 $ 3", 2), ("ab?", 2), (".5", 0)):
        try:
            tokenize(text)
        except error as problem:
            eq(getattr(problem, "position", None), position, f"position for / bei {text!r}")
        else:
            ok(False, f"{text!r} must raise LexError.", f"{text!r} muss LexError auslösen.")


def stretch_more():
    "The operator ** and comments | Der Operator ** und Kommentare"
    eq(
        cut("2**3 * 4"),
        [("NUMBER", "2"), ("OPERATOR", "**"), ("NUMBER", "3"), ("OPERATOR", "*"), ("NUMBER", "4")],
        'tokenize("2**3 * 4")',
    )
    eq(cut("1 # one\n2"), [("NUMBER", "1"), ("NUMBER", "2")], "comment / Kommentar")
