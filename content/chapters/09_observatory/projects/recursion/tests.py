import ast

from pq import eq, get, ok, source


def calls_itself(name):
    for node in ast.walk(ast.parse(source())):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            found = [
                n
                for n in ast.walk(node)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name
            ]
            ok(
                found,
                f"{name}() works, but it does not call itself.",
                f"{name}() klappt, ruft sich aber nicht selbst auf.",
            )


def test_factorial():
    "factorial() | factorial()"
    f = get("main", "factorial")
    eq(f(5), 120, "factorial(5)")
    eq(f(0), 1, "factorial(0)")
    eq(f(1), 1, "factorial(1)")
    calls_itself("factorial")


def test_digits():
    "sum_digits() | sum_digits()"
    f = get("main", "sum_digits")
    eq(f(4096), 19, "sum_digits(4096)")
    eq(f(7), 7, "sum_digits(7)")
    eq(f(0), 0, "sum_digits(0)")
    calls_itself("sum_digits")


def test_nested():
    "nested_sum() | nested_sum()"
    f = get("main", "nested_sum")
    data = [1, [2, 3], [4, [5]]]
    eq(f(data), 15, "nested_sum([1, [2, 3], [4, [5]]])")
    eq(data, [1, [2, 3], [4, [5]]], "the list afterwards / die Liste danach")
    eq(f([]), 0, "nested_sum([])")
    eq(f([[[7]]]), 7, "nested_sum([[[7]]])")
    calls_itself("nested_sum")


def stretch_flatten():
    "flatten() | flatten()"
    f = get("main", "flatten")
    eq(f([1, [2, [3]]]), [1, 2, 3], "flatten([1, [2, [3]]])")
    eq(f([[], [[]], 5]), [5], "flatten([[], [[]], 5])")
