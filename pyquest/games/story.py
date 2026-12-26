"""Says in words what a program did between two steps of runner/steps.py."""

import ast
import itertools

DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def branches(code: str) -> dict[int, tuple[str, range]]:
    """For every line with if, while or for: its kind, and the lines of its body.

    A definition has its own name as the kind.
    """
    found = {}
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return found
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.For)):
            kind = type(node).__name__.lower()
            found[node.lineno] = (kind, range(node.body[0].lineno, node.body[-1].end_lineno + 1))
        elif isinstance(node, DEFINITIONS):
            first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
            found[first] = (node.name, range(0))
    return found


def changes(before: dict, now: dict) -> list[str]:
    """The names whose value is new."""
    return [name for name, value in now.items() if before.get(name) != value]


def begins(function, line: int, variables: dict) -> bool:
    """Whether a call of this function starts here: at its first line, and only with its parameters."""
    body = [n for n in function.body if not isinstance(n, (ast.Global, ast.Nonlocal))]
    if ast.get_docstring(function) is not None:
        body = body[1:]
    given = {n.arg for n in ast.walk(function.args) if isinstance(n, ast.arg)}
    return bool(body) and line <= body[0].lineno and set(variables) <= given


def line_values(steps: list[dict], out: str, code: str, most: int = 6) -> dict[int, str]:
    """For every line of a program what it did: "n = 1, 2, 3", "returns 5" or "prints" text after an arrow."""
    names, extra, last, printing = {}, {}, {}, []
    try:
        tree = ast.parse(code)
        defined = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        printing = [
            n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call) and ast.unparse(n.func) == "print"
        ]
    except SyntaxError:
        return {}

    def add(place: dict, line: int, name: str, value: str) -> None:
        place.setdefault(line, {}).setdefault(name, []).append(value)

    for before, now in itertools.pairwise(steps):
        old, new = before["frames"], now["frames"]
        last[len(old)] = before["line"]
        caller = last.get(len(new), before["line"]) if len(new) < len(old) else before["line"]
        if "back" in now:
            name, value = now["back"]
            if value != "None" and not name.startswith("<"):  # not the inside of a comprehension
                add(extra, before["line"], "←", value)
        again = "back" in now and len(new) == len(old)  # one function ended and the next one began
        if len(new) > len(old) or again:
            inside = [n for n in defined if n.lineno <= now["line"] <= n.end_lineno]
            function = max(inside, key=lambda n: n.lineno) if inside else None
            if function and begins(function, now["line"], new[-1][1]):  # otherwise a generator goes on
                for name, value in new[-1][1].items():
                    if name not in ("self", "cls"):
                        add(names, function.lineno, name, value)
        elif len(new) < len(old) or new[-1][0] == old[-1][0]:
            earlier = old[len(new) - 1][1]
            for name in changes(earlier, new[-1][1]):
                add(names, caller, name, new[-1][1][name])
        printed = out[before["out"] : now["out"]].strip("\n")
        if printed:
            here = before["line"] in printing and not (
                "back" in now and caller in printing and now["back"][1] != "None"
            )
            add(extra, before["line"] if here else caller, "→", printed.replace("\n", " / "))

    def words(values: list[str]) -> str:
        return ", ".join(values if len(values) <= most else [*values[: most - 1], "…", values[-1]])

    found = {}
    for line in {*names, *extra}:
        parts = [f"{name} = {words(values)}" for name, values in names.get(line, {}).items()]
        parts += [
            f"{sign} {' | '.join(v[:3] + ['…'] * (len(v) > 3))}" for sign, v in extra.get(line, {}).items()
        ]
        found[line] = "   ".join(parts)
    return found


def tell(steps: list[dict], number: int, code: str, out: str, error: str = "") -> list[tuple[str, dict]]:
    """What happened just before this step, as (text key, values)."""
    now = steps[number]
    if number == 0:
        return [("watch_start", {})] if len(steps) > 1 or not error else [("watch_error", {"error": error})]
    before, found = steps[number - 1], []
    old, new = before["frames"], now["frames"]
    if "back" in now:
        name, value = now["back"]
        found.append(("watch_back" if value != "None" else "watch_back_none", {"name": name, "value": value}))
    if len(new) > len(old) or ("back" in now and len(new) == len(old) and new[-1][0] != old[-1][0]):
        found.append(("watch_call", {"name": new[-1][0]}))
    else:
        for depth in range(min(len(old), len(new))):
            if old[depth][0] == new[depth][0]:
                for name in changes(old[depth][1], new[depth][1]):
                    key = "watch_changed" if name in old[depth][1] else "watch_new"
                    found.append((key, {"name": name, "value": new[depth][1][name]}))
    printed = out[before["out"] : now["out"]].strip("\n")
    if printed:
        found.append(("watch_printed", {"text": printed.replace("\n", "` `")}))
    kind, body = branches(code).get(before["line"], ("", range(0)))
    if kind and len(new) == len(old):
        inside = now["line"] in body
        if kind not in ("if", "while", "for"):
            found.append(("watch_def", {"name": kind}))
        elif kind == "for":
            if not inside:
                found.append(("watch_loop_end", {}))
        else:
            found.append((f"watch_{kind}_{'yes' if inside else 'no'}", {}))
    if now["line"] == 0:
        found.append(("watch_error", {"error": error}) if error else ("watch_end", {}))
    return found
