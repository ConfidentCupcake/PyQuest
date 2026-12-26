import ast
import random

from pq import eq, get, ok, source

BLOCKS = (ast.For, ast.While, ast.If, ast.With, ast.Try)


def old(data):
    """What Mira's program does."""
    text, total = "", 0
    for line in data.split("\n"):
        if line:
            name, amount, price = line.split(",")
            name, amount, price = name.strip(), int(amount), float(price)
            if amount > 0:
                cost = amount * price
                if name == "tea" and amount >= 10:
                    cost = cost - cost * 0.1
                if name == "cake" and amount >= 5:
                    cost = cost - cost * 0.2
                text += f"{name} {amount} x {price:.2f} = {cost:.2f}\n"
                total += cost
    return text + f"total {total:.2f}" if total else "nothing"


def functions():
    return [node for node in ast.walk(ast.parse(source())) if isinstance(node, ast.FunctionDef)]


def test_same():
    "It still does the same | Es tut noch dasselbe"
    receipt = get("main", "receipt")
    dice = random.Random(4)
    cases = ["", "tea,10,1", "tea,9,1", "cake,5,1", "cake,4,1", "rope,0,3", "tea,-1,3\n\n"]
    for _ in range(60):
        rows = [
            f"{dice.choice(['tea', 'cake', 'rope'])}, {dice.randint(-1, 14)}, {dice.randint(1, 900) / 100}"
            for _ in range(dice.randint(1, 4))
        ]
        cases.append("\n".join(rows))
    for data in cases:
        eq(receipt(data), old(data), f"receipt({data!r})")


def test_length():
    "No function has more than 15 lines | Keine Funktion hat mehr als 15 Zeilen"
    for node in functions():
        lines = node.end_lineno - node.lineno + 1
        ok(lines <= 15, f"{node.name} has {lines} lines.", f"{node.name} hat {lines} Zeilen.")


def test_names():
    "No names of one letter | Keine Namen aus einem Buchstaben"
    tree = ast.parse(source())
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    names |= {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)} | {n.name for n in functions()}
    short = sorted(name for name in names if len(name) == 1 and name != "_")
    ok(not short, f"Still there: {', '.join(short)}", f"Noch da: {', '.join(short)}")


def test_twice():
    "No line appears twice | Keine Zeile kommt doppelt vor"
    lines = [line.strip() for line in source().splitlines() if len(line.strip()) > 24]
    twice = [line for line in lines if lines.count(line) > 1]
    ok(not twice, f"Twice: {twice[:1]}", f"Doppelt: {twice[:1]}")


def test_depth():
    "At most three blocks inside each other | Höchstens drei Blöcke ineinander"

    def depth(node):
        inside = max((depth(child) for child in ast.iter_child_nodes(node)), default=0)
        return inside + isinstance(node, BLOCKS)

    for node in functions():
        ok(depth(node) <= 3, f"{node.name} is {depth(node)} blocks deep.", f"{node.name} ist {depth(node)} Blöcke tief.")


def stretch_numbers():
    "No magic numbers in the functions | Keine magischen Zahlen in den Funktionen"
    found = {
        n.value
        for node in functions()
        for n in ast.walk(node)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and n.value in (10, 5, 0.1, 0.2, 0.9, 0.8)
    }
    ok(not found, f"Still there: {sorted(found)}", f"Noch da: {sorted(found)}")
