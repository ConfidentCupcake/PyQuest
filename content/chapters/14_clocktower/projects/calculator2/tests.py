import ast

from pq import eq, get, need, near, ok, raises, source


def check(text, want):
    near(get("calc", "calculate")(text), want, f"calculate({text!r})", places=6)


def test_simple():
    "The four operators | Die vier Rechenarten"
    for text, want in (("2 + 3", 5), ("7-9", -2), ("2.5 * 4", 10), ("7 / 2", 3.5), ("42", 42)):
        check(text, want)


def test_order():
    "Precedence and brackets | Rangfolge und Klammern"
    for text, want in (
        ("2 + 3 * 4", 14),
        ("2 * (3 + 4.5)", 15),
        ("((2)) * (1 + (2 - 1))", 4),
        ("20 - 2 * 3", 14),
    ):
        check(text, want)


def test_left():
    "From left to right | Von links nach rechts"
    check("10 - 4 - 3", 3)
    check("24 / 4 / 2", 3)


def test_minus():
    "A minus sign in front | Ein Minus davor"
    for text, want in (("-2 * 3", -6), ("4 - -1", 5), ("-(1 + 2)", -3)):
        check(text, want)


def test_tree():
    "parse() builds the right tree | parse() baut den richtigen Baum"
    parse = get("calc", "parse")
    import nodes

    node, number, binop = need(nodes, "Node"), need(nodes, "Number"), need(nodes, "BinOp")
    ok(
        issubclass(number, node) and issubclass(binop, node),
        "Number and BinOp must inherit from Node.",
        "Number und BinOp müssen von Node erben.",
    )
    tree = parse("2 + 3 * 4")
    ok(
        isinstance(tree, binop) and isinstance(tree.right, binop) and isinstance(tree.left, number),
        "The tree of 2 + 3 * 4 has the wrong shape.",
        "Der Baum von 2 + 3 * 4 hat die falsche Form.",
    )
    eq((tree.operator, tree.right.operator, tree.left.value), ("+", "*", 2), "operators and left value")


def test_errors():
    "Invalid input raises ParseError | Ungültige Eingaben lösen ParseError aus"
    calculate, error = get("calc", "calculate", "ParseError")
    for text in ("2 +", "(3", "4 5", "", ")", "* 2", "(1 + 2))"):
        try:
            raises(error, calculate, text)
        except Exception as problem:
            problem.en, problem.de = f"{text!r}: {problem.en}", f"{text!r}: {problem.de}"
            raise


def test_no_eval():
    "Works without eval | Kommt ohne eval aus"
    names = {n.id for n in ast.walk(ast.parse(source("calc.py"))) if isinstance(n, ast.Name)}
    ok(not names & {"eval", "exec"}, "Do not use eval or exec.", "Benutze weder eval noch exec.")


def stretch_variables():
    "Variables | Variablen"
    calculate = get("calc", "calculate")
    variables = {}
    eq(calculate("x = 5", variables), 5.0, 'calculate("x = 5", variables)')
    eq(calculate("y = x * 2", variables), 10.0, 'calculate("y = x * 2", variables)')
    eq(calculate("(y - x) / 2", variables), 2.5, 'calculate("(y - x) / 2", variables)')
    from calc import ParseError

    raises((ParseError, NameError), calculate, "z + 1", variables)
