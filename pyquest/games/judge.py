"""Asks Python itself: the answer to a question, step by step, and similar questions.

Only code from the course runs here, never code from the player. It gets a limit of steps,
because changed copies of a program can run forever.
"""

import ast
import contextlib
import io
import random
import re
import sys
import tokenize
import warnings

LIMIT = 4000  # lines that may run
NAME = "question"  # the file name of the code in here
WINDOW = re.compile(
    r"tkinter|flask|pygame\.(init|quit|display|event|mixer)"
)  # would touch the game's own window
# Changed copies of these could wait forever, use the internet or leave something on the disk.
WAITING = re.compile(
    r"\b(threading|queue|concurrent|asyncio|subprocess|socket|urlopen|sleep|input|open|write_text|mkdir)\b"
)
WORDS = {
    3: ("cat", "sun", "map", "bus", "owl"),
    4: ("moon", "ship", "gold", "tree", "bird"),
    5: ("piano", "tiger", "cloud", "bread", "robot"),
    6: ("rocket", "planet", "garden", "monkey", "castle"),
}


class TooLong(BaseException):
    """No Exception, so that a program with try/except cannot catch it."""


@contextlib.contextmanager
def limited(steps: int = LIMIT):
    """Stop code that runs for too many lines."""
    left, old = [steps], sys.gettrace()

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != NAME:
            return None  # never interrupt a library, least of all while it is being imported
        if event == "line":
            left[0] -= 1
            if left[0] < 0:
                raise TooLong
        return tracer

    sys.settrace(tracer)
    try:
        yield
    finally:
        sys.settrace(old)


def run(code: str | ast.Module, kind: str) -> str | None:
    """The answer to a question of this kind, or None when the program does not fit to it."""
    source = code if isinstance(code, str) else ast.unparse(code)
    if WINDOW.search(source) or WAITING.search(source):
        return None
    try:
        tree = ast.parse(code) if isinstance(code, str) else code
        space, out = {"__name__": "__main__"}, io.StringIO()
        last = None
        if kind in ("value", "type"):
            if not isinstance(tree.body[-1], ast.Expr):
                return None
            last = ast.Expression(tree.body[-1].value)
            tree = ast.Module(tree.body[:-1], [])
        with limited(), contextlib.redirect_stdout(out), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            exec(compile(tree, NAME, "exec"), space)
            if last:
                value = eval(compile(last, NAME, "eval"), space)
                return repr(value) if kind == "value" else type(value).__name__
    except (TooLong, SystemExit):
        return None
    except Exception as error:
        return type(error).__name__ if kind == "error" else None
    return (
        "\n".join(line.rstrip() for line in out.getvalue().strip().split("\n")) if kind == "prints" else None
    )


def crash(code: str) -> tuple[int, str, str]:
    """Where a program of the course stops, and with which error: (line, kind, message).

    Without the limit of steps: watching a program changes the line that a RecursionError reports.
    """
    try:
        with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            exec(compile(code, NAME, "exec"), {"__name__": "__main__"})
    except Exception as error:
        lines, place = [], error.__traceback__
        while place:
            if place.tb_frame.f_code.co_filename == NAME:
                lines.append(place.tb_lineno)
            place = place.tb_next
        message = error.msg if isinstance(error, SyntaxError) else str(error)
        return (lines[-1] if lines else error.lineno), type(error).__name__, message
    raise ValueError(f"this program does not stop with an error: {code!r}")


# --- one step after the other -----------------------------------------------------
PARTS = (
    ast.BinOp,
    ast.UnaryOp,
    ast.Compare,
    ast.BoolOp,
    ast.Call,
    ast.Subscript,
    ast.IfExp,
    ast.JoinedStr,
    ast.ListComp,
    ast.SetComp,
    ast.DictComp,
)


def literal(node) -> bool:
    try:
        ast.literal_eval(node)
    except (ValueError, TypeError, SyntaxError):
        return False
    return not isinstance(node, ast.BinOp)


def reduce(node, space: dict):
    """The same expression with its first part worked out, or None when nothing is left to do."""
    if not isinstance(node, ast.AST) or literal(node):
        return None
    for name, value in ast.iter_fields(node):
        items = value if isinstance(value, list) else [value]
        for number, item in enumerate(items):
            new = reduce(item, space)
            if new is not None:
                if isinstance(value, list):
                    value[number] = new
                else:
                    setattr(node, name, new)
                return node
    if not isinstance(node, PARTS):
        return None
    try:
        with limited():
            value = eval(compile(ast.fix_missing_locations(ast.Expression(node)), NAME, "eval"), space)
        new = ast.parse(repr(value), mode="eval").body
        return new if literal(new) else None
    except (Exception, TooLong):
        return None


def steps(code: str) -> list[str]:
    """An expression, worked out part by part: 2 + 3 * 4, 2 + 12, 14.

    A single print(...) is worked out inside its brackets. Longer programs give an empty list;
    they can be watched line by line instead.
    """
    try:
        *before, last = ast.parse(code).body
    except (SyntaxError, ValueError):
        return []
    if not isinstance(last, ast.Expr) or any(not isinstance(s, (ast.Import, ast.ImportFrom)) for s in before):
        return []
    space, tree = {}, last.value
    exec(compile(ast.Module(before, []), NAME, "exec"), space)
    printing = isinstance(tree, ast.Call) and isinstance(tree.func, ast.Name) and tree.func.id == "print"
    found = [ast.get_source_segment(code, last.value) or ""]
    while len(found) < 8:
        if printing:
            changed = False
            for number, item in enumerate(tree.args):
                new = reduce(item, space)
                if new is not None:
                    tree.args[number], changed = new, True
                    break
        else:
            new = reduce(tree, space)
            changed, tree = new is not None, new if new is not None else tree
        if not changed:
            break
        text = ast.unparse(tree)
        if text.replace("'", '"') != found[-1].replace("'", '"'):
            found.append(text)
    return found


# --- similar questions --------------------------------------------------------------
def other_number(text: str, dice: random.Random) -> str:
    if re.fullmatch(r"\d+", text):
        value = int(text)
        if value in (0, 10) or value > 99:
            return text
        near = [n for n in range(max(min(value, 2), value - 3), value + 5) if n != value]
        return str(dice.choice(near))
    if re.fullmatch(r"\d+\.\d", text):
        return str(float(text) + dice.choice((-0.5, 0.5, 1, 1.5, 2)) if float(text) >= 1 else float(text))
    return text


def change(code: str, dice: random.Random, share: float) -> str:
    """The same program with other numbers and words. Equal words stay equal."""
    words, lines = {}, code.split("\n")
    tokens = [
        token
        for token in tokenize.generate_tokens(io.StringIO(code).readline)
        if token.start[0] == token.end[0]
        and (token.type in (tokenize.NUMBER, tokenize.STRING) or token.string in ("True", "False"))
    ]
    for token in reversed(tokens):
        old, new = token.string, token.string
        if old in words:
            new = words[old]
        elif old in ("True", "False"):
            new = dice.choice(("True", "False"))
        elif token.type == tokenize.NUMBER and dice.random() < share:
            new = other_number(old, dice)
        elif token.type == tokenize.STRING and "import" not in code and dice.random() < share:
            match = re.fullmatch(r"([\"'])([a-z]{3,6})\1", old)
            if match:
                new = match[1] + dice.choice(WORDS[len(match[2])]) + match[1]
        if token.type == tokenize.STRING:
            words[old] = new
        row = token.start[0] - 1
        lines[row] = lines[row][: token.start[1]] + new + lines[row][token.end[1] :]
    return "\n".join(lines)


def similar(question: dict, dice: random.Random) -> dict | None:
    """A question of the same kind with other values. Python itself works out the answer."""
    kind, code = question["kind"], question.get("code", "")
    if not code or kind not in ("value", "prints", "type", "error"):
        return None
    for attempt in range(30):
        try:
            new = change(code, dice, 0.75 if attempt < 20 else 0.4)
        except (tokenize.TokenError, IndentationError):
            return None
        answer = run(new, kind) if new != code else None
        if not answer or " at 0x" in answer or len(answer) > 60 or answer.count("\n") > 3:
            continue
        if kind in ("value", "prints") and answer == question["answer"]:
            continue
        if kind in ("type", "error") and answer != question["answer"]:
            continue
        if re.search(r"\d\.\d{4}", answer) and not re.search(r"\d\.\d{4}", question["answer"]):
            continue  # nobody wants to type 2.3333333333333335
        kept = {key: question[key] for key in ("ask", "options") if key in question}
        return {**kept, "id": question["id"], "kind": kind, "code": new, "answer": answer, "why": {}}
    return None
