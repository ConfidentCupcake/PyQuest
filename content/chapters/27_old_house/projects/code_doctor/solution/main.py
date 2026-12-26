import ast
from pathlib import Path


def nodes(source, *kinds):
    found = [node for node in ast.walk(ast.parse(source)) if isinstance(node, kinds)]
    return sorted(found, key=lambda node: (node.lineno, node.col_offset))


def outline(source):
    return [(node.lineno, node.name) for node in nodes(source, ast.FunctionDef, ast.ClassDef)]


def long_functions(source, limit):
    return [n.name for n in nodes(source, ast.FunctionDef) if n.end_lineno - n.lineno + 1 > limit]


def short_names(source):
    names = {node.id for node in nodes(source, ast.Name)}
    names |= {node.arg for node in nodes(source, ast.arg)}
    names |= {node.name for node in nodes(source, ast.FunctionDef)}
    return sorted(name for name in names if len(name) == 1 and name != "_")


def magic_numbers(source):
    tree = ast.parse(source)
    named = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and all(
            isinstance(target, ast.Name) and target.id.isupper() for target in node.targets
        ):
            named |= {id(part) for part in ast.walk(node)}
    numbers = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and id(node) not in named:
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                numbers.add(node.value)
    return sorted(numbers - {0, 1, 2})


def without_docstring(source):
    return [node.name for node in nodes(source, ast.FunctionDef) if not ast.get_docstring(node)]


if __name__ == "__main__":
    source = Path("patient.py").read_text(encoding="utf-8")
    for line, name in outline(source):
        print(f"line {line}: {name}")
    print("too long:", long_functions(source, 8))
    print("short names:", short_names(source))
    print("magic numbers:", magic_numbers(source))
    print("no docstring:", without_docstring(source))
