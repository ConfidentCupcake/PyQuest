"""Finds out what somebody was probably thinking when an answer is wrong.

Every misunderstanding is written down as a change of the program: whoever thinks that range(4)
includes the 4 reads range(5). If the changed program gives exactly the wrong answer, that is
most likely what happened. The names lead to the texts wrong_<name> in content/i18n.
"""

import ast
import copy
import re

from pyquest.games.judge import run
from pyquest.games.rules import same_answer

RANK = {ast.Add: 1, ast.Sub: 1, ast.Mult: 2, ast.Div: 2, ast.FloorDiv: 2, ast.Mod: 2, ast.Pow: 4}
TEXT_METHODS = ("upper", "lower", "strip", "replace", "title", "capitalize", "swapcase", "lstrip", "rstrip")
LIST_METHODS = ("sort", "append", "reverse", "extend", "insert")


def call(name: str, *args) -> ast.Call:
    return ast.Call(ast.Name(name, ast.Load()), list(args), [])


def number(node) -> int | None:
    """The value of a plain whole number, also a negative one."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        value = number(node.operand)
        return -value if value is not None else None
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    return None


def constant(value: int):
    return ast.Constant(value)


def is_call(node, *names) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in names


def is_method(node, *names) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in names


# --- changes of one node: each returns the new node, or None when it does not apply -----------------
def flatten(node, operands: list, operators: list) -> None:
    """a + b * c without brackets as [a, b, c] and [+, *]. Parts in brackets stay whole."""
    rank = RANK.get(type(node.op), 9)
    for side, child in (("left", node.left), ("right", node.right)):
        inner = RANK.get(type(child.op), 9) if isinstance(child, ast.BinOp) else 99
        plain = inner > rank or inner == rank and (side == "left") == (rank != 4)
        if isinstance(child, ast.BinOp) and plain:
            flatten(child, operands, operators)
        else:
            operands.append(child)
        if side == "left":
            operators.append(node.op)


def fold(node, backwards: bool):
    if not isinstance(node, ast.BinOp):
        return None
    operands, operators = [], []
    flatten(node, operands, operators)
    if len(operators) < 2:
        return None
    if backwards:
        result = operands.pop()
        while operators:
            result = ast.BinOp(operands.pop(), operators.pop(), result)
        return result
    result = operands.pop(0)
    while operators:
        result = ast.BinOp(result, operators.pop(0), operands.pop(0))
    return result


def left_to_right(node):
    return fold(node, False)


def right_to_left(node):
    return fold(node, True)


def operator_change(old, new):
    def changed(node):
        if isinstance(node, ast.BinOp) and isinstance(node.op, old):
            return ast.BinOp(node.left, new(), node.right)
        if isinstance(node, ast.AugAssign) and isinstance(node.op, old):
            return ast.AugAssign(node.target, new(), node.value)
        return None

    return changed


def floor_cut(node):
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.FloorDiv):
        return call("int", ast.BinOp(node.left, ast.Div(), node.right))
    return None


def round_up(node):
    if is_call(node, "round") and len(node.args) == 1:
        return call("int", ast.BinOp(node.args[0], ast.Add(), ast.Constant(0.5)))
    return None


def digits_added(node):
    def as_number(part):
        if isinstance(part, ast.Constant) and isinstance(part.value, str) and part.value.isdigit():
            return ast.Constant(int(part.value))
        return None

    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mult)):
        left, right = as_number(node.left), as_number(node.right)
        if left or right:
            return ast.BinOp(left or node.left, node.op, right or node.right)
    return None


def index_from_one(node):
    if isinstance(node, ast.Subscript) and not isinstance(node.value, ast.Dict):
        value = number(node.slice)
        if value and value > 0:
            return ast.Subscript(node.value, constant(value - 1), node.ctx)
    return None


def slice_change(what: str, step: int):
    def changed(node):
        if isinstance(node, ast.Slice) and (value := number(getattr(node, what))) is not None:
            new = copy.copy(node)
            if value + step == 0 and value < 0:
                setattr(new, what, None)
            elif value >= 0 and value + step < 0:
                return None
            else:
                setattr(new, what, constant(value + step))
            return new
        return None

    return changed


def step_ignored(node):
    return ast.Slice(node.lower, node.upper) if isinstance(node, ast.Slice) and node.step else None


def range_change(kind: str):
    def changed(node):
        if not is_call(node, "range"):
            return None
        args = list(node.args)
        if kind == "start":
            return (
                call("range", constant(1), ast.BinOp(args[0], ast.Add(), constant(1)))
                if len(args) == 1
                else None
            )
        back = len(args) == 3 and (number(args[2]) or 1) < 0
        end = 0 if len(args) == 1 else 1
        args[end] = ast.BinOp(args[end], ast.Sub() if back else ast.Add(), constant(1))
        return call("range", *args)

    return changed


def condition(value: bool):
    def changed(node):
        if isinstance(node, ast.If):
            return ast.If(ast.Constant(value), node.body, node.orelse)
        if isinstance(node, ast.IfExp):
            return ast.IfExp(ast.Constant(value), node.body, node.orelse)
        if isinstance(node, ast.comprehension) and node.ifs and value:
            return ast.comprehension(node.target, node.iter, [], node.is_async)
        return None

    return changed


def boundary(node):
    swap = {ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Lt: ast.LtE, ast.LtE: ast.Lt}
    if isinstance(node, ast.Compare) and type(node.ops[0]) in swap:
        return ast.Compare(node.left, [swap[type(node.ops[0])](), *node.ops[1:]], node.comparators)
    return None


def and_or(node):
    if isinstance(node, ast.BoolOp):
        return ast.BoolOp(ast.Or() if isinstance(node.op, ast.And) else ast.And(), node.values)
    return None


def jump(node):
    if isinstance(node, ast.Break):
        return ast.Continue()
    return ast.Break() if isinstance(node, ast.Continue) else None


def no_jump(node):
    return ast.Pass() if isinstance(node, (ast.Break, ast.Continue)) else None


def copied(node):
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Name):
        source = ast.parse("__import__('copy').copy(0)", mode="eval").body
        source.args = [node.value]
        return ast.Assign(node.targets, source)
    return None


def not_copied(node):
    if is_method(node, "copy") and not node.args:
        return node.func.value
    return None


def text_in_place(node):
    if isinstance(node, ast.Expr) and is_method(node.value, *TEXT_METHODS):
        owner = node.value.func.value
        if isinstance(owner, ast.Name):
            return ast.Assign([ast.Name(owner.id, ast.Store())], node.value)
    return None


def not_stored(node):
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and len(node.value.args) == 1:
        argument = node.value.args[0]
        if isinstance(node.value.func, ast.Name) and isinstance(argument, ast.Name):
            return ast.Assign([ast.Name(argument.id, ast.Store())], node.value)
    return None


def list_returns(node):
    """print(a.sort()) shows the sorted list: that is what many people expect."""
    if is_method(node, *LIST_METHODS):
        return ast.Subscript(ast.Tuple([node, node.func.value], ast.Load()), constant(1), ast.Load())
    return None


def sorted_changes(node):
    if is_call(node, "sorted") and isinstance(node.args[0], ast.Name):
        inner = ast.Call(ast.Attribute(node.args[0], "sort", ast.Load()), [], node.keywords)
        return ast.Subscript(ast.Tuple([inner, node.args[0]], ast.Load()), constant(1), ast.Load())
    return None


def pop_other_end(node):
    if is_method(node, "pop") and (not node.args or number(node.args[0]) == 0):
        return ast.Call(node.func, [] if node.args else [constant(0)], [])
    return None


def no_return(node):
    returns = any(isinstance(n, (ast.Return, ast.Yield)) for n in ast.walk(node))
    if isinstance(node, ast.FunctionDef) and not returns and isinstance(node.body[-1], ast.Expr):
        last = node.body[-1].value
        if not is_call(last, "print"):
            return ast.FunctionDef(
                node.name, node.args, [*node.body[:-1], ast.Return(last)], node.decorator_list
            )
    return None


def after_return(node):
    if isinstance(node, ast.FunctionDef):
        place = next((i for i, part in enumerate(node.body) if isinstance(part, ast.Return)), None)
        if place is not None and place < len(node.body) - 1:
            body = [*node.body[:place], *node.body[place + 1 :], node.body[place]]
            return ast.FunctionDef(node.name, node.args, body, node.decorator_list)
    return None


def assign_only(node):
    return ast.Assign([node.target], node.value) if isinstance(node, ast.AugAssign) else None


def print_option(name: str):
    def changed(node):
        if is_call(node, "print") and any(k.arg == name for k in node.keywords):
            return ast.Call(node.func, node.args, [k for k in node.keywords if k.arg != name])
        return None

    return changed


def option_ignored(node):
    if (is_call(node, "sorted") or is_method(node, "sort")) and node.keywords:
        return ast.Call(node.func, node.args, node.keywords[:-1])
    return None


def enumerate_from_one(node):
    return call("enumerate", node.args[0], constant(1)) if is_call(node, "enumerate") else None


def length_like_index(node):
    return ast.BinOp(node, ast.Sub(), constant(1)) if is_call(node, "len") else None


def curly_kept(node):
    if isinstance(node, ast.FormattedValue) and node.conversion == -1:
        return ast.Constant("{" + ast.unparse(node.value) + "}")
    return None


def format_ignored(node):
    if isinstance(node, ast.FormattedValue) and node.format_spec:
        return ast.FormattedValue(node.value, node.conversion, None)
    return None


def set_keeps_double(node):
    return ast.List(node.elts, ast.Load()) if isinstance(node, ast.Set) else None


def used_twice(node):
    return ast.ListComp(node.elt, node.generators) if isinstance(node, ast.GeneratorExp) else None


# --- changes of the whole program ---------------------------------------------------------------
def every_body(tree):
    for node in ast.walk(tree):
        for name in ("body", "orelse"):
            if isinstance(getattr(node, name, None), list):
                yield getattr(node, name)


def elif_is_if(tree) -> bool:
    """if/elif/else as separate ifs: every true branch runs."""
    for body in every_body(tree):
        for place, node in enumerate(body):
            if isinstance(node, ast.If) and len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
                body.insert(place + 1, node.orelse[0])
                node.orelse = []
                return True
    return False


def if_is_elif(tree) -> bool:
    for body in every_body(tree):
        for place, (first, second) in enumerate(zip(body, body[1:], strict=False)):
            if isinstance(first, ast.If) and isinstance(second, ast.If) and not first.orelse:
                first.orelse = [second]
                del body[place + 1]
                return True
    return False


def def_runs(tree) -> bool:
    """Whoever thinks that def already runs the function expects its output at that place."""
    for place, node in enumerate(tree.body):
        if isinstance(node, ast.FunctionDef) and not node.args.args:
            tree.body.insert(place + 1, ast.Expr(call(node.name)))
            return True
    return False


def local_is_global(tree) -> bool:
    outer = {
        t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)
    }
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            inner = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
            names = sorted((inner & outer) - {a.arg for a in node.args.args})
            if names and not any(isinstance(n, ast.Global) for n in ast.walk(node)):
                node.body.insert(0, ast.Global(names))
                return True
    return False


def names_linked(tree) -> bool:
    """b = a, later a = 5: whoever thinks that b follows a reads a instead of b."""
    for place, node in enumerate(tree.body):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Name):
            target = node.targets[0]
            if isinstance(target, ast.Name):
                for other in ast.walk(ast.Module(tree.body[place + 1 :], [])):
                    if isinstance(other, ast.Name) and other.id == target.id:
                        other.id = node.value.id
                del tree.body[place]
                return True
    return False


# name -> (the change, the word in the glossary that explains it)
NODES = {
    "left_to_right": (left_to_right, "precedence"),
    "right_to_left": (right_to_left, "precedence"),
    "div_floor": (operator_change(ast.Div, ast.FloorDiv), "/"),
    "floor_div": (operator_change(ast.FloorDiv, ast.Div), "//"),
    "floor_cut": (floor_cut, "//"),
    "mod_div": (operator_change(ast.Mod, ast.FloorDiv), "%"),
    "div_mod": (operator_change(ast.FloorDiv, ast.Mod), "//"),
    "mod_is_div": (operator_change(ast.Mod, ast.Div), "%"),
    "pow_mul": (operator_change(ast.Pow, ast.Mult), "**"),
    "round_up": (round_up, "round()"),
    "digits_added": (digits_added, "str"),
    "index_from_one": (index_from_one, "index"),
    "slice_end": (slice_change("upper", 1), "slice"),
    "slice_start": (slice_change("lower", -1), "slice"),
    "step_ignored": (step_ignored, "slice"),
    "range_end": (range_change("end"), "range()"),
    "range_start": (range_change("start"), "range()"),
    "condition_true": (condition(True), "if"),
    "condition_false": (condition(False), "if"),
    "boundary": (boundary, "=="),
    "and_or": (and_or, "and / or / not"),
    "jump": (jump, "break / continue"),
    "no_jump": (no_jump, "break / continue"),
    "copied": (copied, "reference"),
    "not_copied": (not_copied, "reference"),
    "text_in_place": (text_in_place, "text methods"),
    "not_stored": (not_stored, "return"),
    "list_returns": (list_returns, "None"),
    "sorted_changes": (sorted_changes, "sorted() / sort()"),
    "option_ignored": (option_ignored, "sorted() / sort()"),
    "pop_other_end": (pop_other_end, "pop() / remove()"),
    "no_return": (no_return, "return"),
    "after_return": (after_return, "return"),
    "assign_only": (assign_only, "+="),
    "end_ignored": (print_option("end"), "print()"),
    "sep_ignored": (print_option("sep"), "print()"),
    "enumerate_from_one": (enumerate_from_one, "enumerate()"),
    "length_like_index": (length_like_index, "len()"),
    "curly_kept": (curly_kept, "f-string"),
    "format_ignored": (format_ignored, "f-string"),
    "set_keeps_double": (set_keeps_double, "set"),
    "used_twice": (used_twice, "generator"),
}
PROGRAMS = {
    "elif_is_if": (elif_is_if, "elif"),
    "if_is_elif": (if_is_elif, "elif"),
    "def_runs": (def_runs, "def"),
    "local_is_global": (local_is_global, "scope"),
    "names_linked": (names_linked, "variable"),
}
# Mistakes that show in the answer itself
WRITING = {
    "nothing": None,
    "needs_quotes": "str",
    "no_quotes": "print()",
    "capital": "bool",
    "float_wanted": "float",
    "int_wanted": "int",
    "spaces": "print()",
    "error_name": "traceback",
    "no_error": "traceback",
    "opposite": "bool",
    "type_name": "type",
}
WORD = {name: word for table in (NODES, PROGRAMS) for name, (_, word) in table.items()} | WRITING
TYPE_NAMES = {
    "str": "string text zeichenkette",
    "int": "integer ganzzahl number zahl",
    "float": "decimal kommazahl dezimalzahl double",
    "bool": "boolean wahrheitswert",
    "dict": "dictionary wörterbuch",
    "list": "liste array",
    "tuple": "tupel",
    "set": "menge",
}


class Change(ast.NodeTransformer):
    """Applies a change to every node, or only to the one with a certain number."""

    def __init__(self, change, only: int | None):
        self.change, self.only, self.count = change, only, 0

    def visit(self, node):
        new = self.change(node)
        if new is not None:
            self.count += 1
            if self.only in (None, self.count - 1):
                new = ast.copy_location(new, node) if hasattr(node, "lineno") else new
                for name, value in ast.iter_fields(node):  # go on inside, where the parts are the old ones
                    if getattr(new, name, None) is value:
                        self.inside(new, name, value)
                return new
        return self.generic_visit(node)

    def inside(self, node, name, value) -> None:
        if isinstance(value, ast.AST):
            setattr(node, name, self.visit(value))
        elif isinstance(value, list):
            setattr(node, name, [self.visit(v) if isinstance(v, ast.AST) else v for v in value])


def versions(code: str):
    """Every (name, changed program). First all places at once, then each place alone."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return
    for name, (change, _) in PROGRAMS.items():
        new = copy.deepcopy(tree)
        if change(new):
            yield name, ast.fix_missing_locations(new)
    alone = []
    for name, (change, _) in NODES.items():
        worker = Change(change, None)
        new = worker.visit(copy.deepcopy(tree))
        if worker.count:
            yield name, ast.fix_missing_locations(new)
        alone += [(name, change, i) for i in range(min(worker.count, 6)) if worker.count > 1]
    for name, change, place in alone:
        yield name, ast.fix_missing_locations(Change(change, place).visit(copy.deepcopy(tree)))


def value(text: str):
    try:
        return ast.literal_eval(text.strip())
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return None


def writing(question: dict, given: str) -> str | None:
    """Mistakes that can be seen without running anything."""
    kind, answer, given = question["kind"], question["answer"], given.strip()
    if not given:
        return "nothing"
    if kind == "error":
        return None if re.search(r"(Error|Exception|Iteration)$", given, re.I) else "error_name"
    if kind in ("value", "prints") and re.fullmatch(r"\w+(Error|Exception)", given):
        return "no_error"
    if kind == "type" and given.casefold() in TYPE_NAMES.get(answer, "").split():
        return "type_name"
    if kind not in ("value", "prints"):
        return None
    if given.capitalize() == answer and answer in ("True", "False", "None"):
        return "capital"
    if kind == "value" and isinstance(value(answer), str) and given.strip("'\"") == value(answer).strip():
        return "needs_quotes"
    if kind == "prints" and given[0] in "'\"" and given.strip("'\"") == answer:
        return "no_quotes"
    mine, real = value(given), value(answer)
    if (
        type(mine) in (int, float)
        and type(real) in (int, float)
        and mine == real
        and type(mine) is not type(real)
    ):
        return "float_wanted" if isinstance(real, float) else "int_wanted"
    if kind == "prints" and "".join(given.split()) == "".join(answer.split()):
        return "spaces"
    return None


def find(question: dict, given: str) -> str | None:
    """The name of the most likely mistake, or None."""
    name = writing(question, given)
    if name or question["kind"] not in ("value", "prints", "type") or not question.get("code"):
        return name
    loose = None
    for name, tree in versions(question["code"]):
        result = run(tree, question["kind"])
        if result is None or same_answer(result, question["answer"]):
            continue
        if same_answer(given, result) or question["kind"] == "prints" and given.split() == result.split():
            return name
        mine, theirs = value(given), value(result)
        if loose is None and mine is not None and mine == theirs:
            loose = name
    if given.strip().casefold() == question["answer"].casefold():
        return "capital"
    if {given.strip().capitalize(), question["answer"]} == {"True", "False"}:
        return loose or "opposite"
    return loose
