"""Rules of every mini-game.

Most games are a row of tasks with three lives: Tasks keeps the score, and each game knows how to
make its tasks and how to check an answer. The Type Sorter runs in real time and has its own class.
"""

import ast
import operator
import random
import sys
from fractions import Fraction

TYPES = ("int", "float", "str", "bool")
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


class Tasks:
    """A row of tasks. A wrong answer costs a life and moves on, so every task is seen once."""

    LIVES = 3

    def __init__(self, tasks: list):
        self.tasks, self.index, self.lives = tasks, 0, self.LIVES
        self.right, self.missed = 0, []

    @property
    def task(self):
        return self.tasks[self.index]

    @property
    def over(self) -> bool:
        return self.lives <= 0 or self.index >= len(self.tasks)

    @property
    def won(self) -> bool:
        return self.lives > 0 and self.index >= len(self.tasks)

    def check(self, task, answer) -> bool:
        raise NotImplementedError

    def answer(self, answer) -> bool:
        """Score the answer for the current task. next() then moves on."""
        correct = self.check(self.task, answer)
        if correct:
            self.right += 1
        else:
            self.lives -= 1
            self.missed.append(self.task)
        return correct

    def next(self) -> None:
        self.index += 1


# --- questions -------------------------------------------------------------
def same_answer(typed: str, wanted: str) -> bool:
    """Compare a typed answer: outer spaces never matter, and 'a' equals "a"."""
    exact, wanted = typed.strip(), wanted.strip()
    typed = exact.replace("\\n", "\n")  # printed lines may be typed with \n between them
    if wanted in (exact, typed):
        return True
    if [line.split() for line in typed.split("\n")] == [line.split() for line in wanted.split("\n")]:
        return True
    try:
        first, second = ast.literal_eval(exact), ast.literal_eval(wanted)
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return False
    return type(first) is type(second) and first == second


def question_right(question: dict, typed: str) -> bool:
    answers = [question["answer"], *question.get("accept", [])]
    if any(same_answer(typed, answer) for answer in answers):
        return True
    if question["kind"] == "prints" and any(typed.split() == answer.split() for answer in answers):
        return True  # several lines may be typed in one
    if question["kind"] in ("text", "error", "type"):  # words: capitals do not matter
        return typed.strip().casefold() in {answer.casefold() for answer in answers}
    return False


class Drill(Tasks):
    def check(self, task, answer):
        return question_right(task, answer)


class Unending:
    """Tasks without an end: source(number) makes the next one. Only the lives end it."""

    def __init__(self, source):
        self.source = source
        super().__init__([source(0)])

    @property
    def over(self) -> bool:
        return self.lives <= 0

    @property
    def won(self) -> bool:
        return False

    def next(self) -> None:
        super().next()
        if self.index == len(self.tasks):
            self.tasks.append(self.source(self.index))


class Endless(Unending, Drill):
    """Questions without an end."""


class Placement(Drill):
    """Finds the building at which somebody should begin.

    A right answer goes on to a later building, a wrong one goes back. The steps get smaller, so the
    questions settle where about half of the answers are right.
    """

    LIVES = 0  # nothing to lose here
    COUNT = 18
    START, STEP = 3, 4

    def __init__(self, source, last: int):
        self.source, self.last = source, last  # source(place) gives a question of that building
        self.place, self.step, self.before, self.places = self.START, self.STEP, None, []
        super().__init__([source(self.place)])

    @property
    def over(self) -> bool:
        return self.index >= self.COUNT

    @property
    def won(self) -> bool:
        return self.over

    def answer(self, answer) -> bool:
        correct = super().answer(answer)
        self.places.append(self.place)
        if self.before not in (None, correct):
            self.step = max(1, self.step // 2)
        self.before = correct
        self.place = max(1, min(self.last, self.place + (self.step if correct else -self.step)))
        return correct

    def next(self) -> None:
        super().next()
        if not self.over:
            self.tasks.append(self.source(self.place))

    @property
    def result(self) -> int:
        """The order of the building to begin with."""
        settled = [*self.places[-7:], self.place]
        return max(1, sum(settled) // len(settled))


# --- Type Sorter -----------------------------------------------------------
class Sorter:
    """Values fall one after another. The lane they reach the ground in is the answer."""

    def __init__(self, values: list[str], seed: int, calm: bool = False):
        self.values = values[:]
        random.Random(seed).shuffle(self.values)
        self.index, self.lives, self.right, self.missed = 0, 3, 0, []
        self.height = 0.0  # 0 at the top, 1 at the bins
        self.speed = 0.09 if calm else 0.16  # screen heights per second
        self.lane = 1
        self.last = None  # (value, lane, correct) of the last landing

    @staticmethod
    def type_of(value: str) -> str:
        return type(ast.literal_eval(value)).__name__

    @property
    def value(self) -> str:
        return self.values[self.index]

    @property
    def over(self) -> bool:
        return self.lives <= 0 or self.index >= len(self.values)

    @property
    def won(self) -> bool:
        return self.lives > 0 and self.index >= len(self.values)

    def move(self, step: int) -> None:
        self.lane = max(0, min(len(TYPES) - 1, self.lane + step))

    def drop(self) -> None:
        self.height = 1.0

    def update(self, dt: float) -> bool:
        """Let the value fall. True when it has just landed."""
        if self.over:
            return False
        self.height += self.speed * dt
        if self.height < 1:
            return False
        correct = TYPES[self.lane] == self.type_of(self.value)
        self.last = (self.value, self.lane, correct)
        if correct:
            self.right += 1
        else:
            self.lives -= 1
            self.missed.append(self.value)
        self.index += 1
        self.height, self.speed = 0.0, self.speed * 1.02
        return True


# --- Weight Rack -----------------------------------------------------------
PLATES = (0.5, 1, 2, 5, 10, 20)


def evaluate(node):
    """The value of an arithmetic expression, without eval()."""
    if isinstance(node, ast.Expression):
        return evaluate(node.body)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.UnaryOp):
        return -evaluate(node.operand)
    return OPERATORS[type(node.op)](evaluate(node.left), evaluate(node.right))


def steps(expression: str) -> list[str]:
    """The expression, worked out one operation at a time: "2 + 3 * 4" -> "2 + 12" -> "14"."""
    tree, found = ast.parse(expression, mode="eval"), [expression]

    class Once(ast.NodeTransformer):
        """Replaces the first operation whose two sides are plain numbers."""

        done = False

        def visit_UnaryOp(self, node):
            """-4 is one number, not an operation."""
            self.generic_visit(node)
            return ast.Constant(evaluate(node)) if isinstance(node.operand, ast.Constant) else node

        def visit_BinOp(self, node):
            self.generic_visit(node)
            if not self.done and isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
                self.done = True
                return ast.Constant(evaluate(node))
            return node

    while not isinstance(tree.body, ast.Constant):
        tree = Once().visit(tree)
        found.append(ast.unparse(tree))
    return found


def plates_for(value) -> list[float]:
    """The fewest plates that add up to a value, heavy ones first."""
    rest, found = Fraction(value), []
    for plate in sorted(PLATES, reverse=True):
        while rest >= Fraction(plate):
            rest -= Fraction(plate)
            found.append(plate)
    return found


def total(plates: list[float]) -> str:
    """The plates as a sum: 10 + 2 + 2 = 14."""
    text = " + ".join(f"{plate:g}" for plate in plates)
    return f"{text} = {sum(plates):g}" if len(plates) > 1 else text


class Weight(Tasks):
    def __init__(self, expressions: list[str]):
        super().__init__(expressions)

    def check(self, task, answer):
        return Fraction(answer) == Fraction(evaluate(ast.parse(task, mode="eval")))


# --- Trace -----------------------------------------------------------------
def show(value) -> str:
    return repr(value)


PLAIN = (int, float, str, list, dict, tuple, set, type(None))  # values that can be typed as an answer


def trace(code: str) -> list[dict]:
    """Run a program from the course and note after each line which variables changed.

    Every step is {"line", "name", "value", "before"}; name is None for printed output, and before
    holds the variables that the player already knows.
    """
    found, known, last, printed = [], {}, [None], []
    space = {"print": lambda *a, sep=" ", end="\n": printed.append(sep.join(map(str, a)))}

    def visible(names):
        return {
            k: show(v)
            for k, v in names.items()
            if not k.startswith("__") and k != "print" and isinstance(v, PLAIN)
        }

    def note(frame):
        if last[0] is None:
            return
        now = visible(frame.f_locals)
        for name, value in now.items():
            if known.get(name) != value:
                found.append({"line": last[0], "name": name, "value": value, "before": dict(known)})
                known[name] = value
        while printed:
            found.append({"line": last[0], "name": None, "value": printed.pop(0), "before": dict(known)})

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != "trace" or frame.f_code.co_name != "<module>":
            return None
        if event in ("line", "return"):
            note(frame)
            last[0] = frame.f_lineno
        return tracer

    old = sys.gettrace()
    sys.settrace(tracer)
    try:
        exec(compile(code, "trace", "exec"), space)
    finally:
        sys.settrace(old)
    return found


class Trace(Tasks):
    LIVES = 4

    def __init__(self, programs: list[str], limit: int = 9):
        tasks = []
        for code in programs:
            tasks += [{**step, "code": code} for step in trace(code)[:limit]]
        super().__init__(tasks)

    def check(self, task, answer):
        if task["name"] is None:
            return same_answer(answer, task["value"]) or answer.strip().strip("'\"") == task["value"].strip()
        return same_answer(answer, task["value"])


# --- Slice Shooter ----------------------------------------------------------
class Slices(Tasks):
    """A task is {"data": [...] or text, "slice": "1:4"}. The answer is a set of positions."""

    @staticmethod
    def wanted(task) -> list[int]:
        parts = [int(p) if p.strip() else None for p in task["slice"].split(":")]
        if len(parts) == 1:
            return [range(len(task["data"]))[parts[0]]]
        return list(range(len(task["data"])))[slice(*parts)]

    def check(self, task, answer):
        return sorted(answer) == sorted(self.wanted(task))


# --- Path Finder --------------------------------------------------------------
class Paths(Tasks):
    """A task is {"name", "data", "target"}. The answer is an expression like data["a"][0]."""

    @staticmethod
    def follow(task, text: str) -> tuple[list, object]:
        """The steps of a path and the value it reaches. Raises ValueError for anything else."""
        try:
            node = ast.parse(text.strip(), mode="eval").body
        except (SyntaxError, ValueError):
            raise ValueError(text) from None
        keys = []
        while isinstance(node, ast.Subscript):
            keys.insert(0, ast.literal_eval(node.slice))
            node = node.value
        if not (isinstance(node, ast.Name) and node.id == task["name"]):
            raise ValueError(text)
        value = task["value"]
        for key in keys:
            try:
                value = value[key]
            except (KeyError, IndexError, TypeError):
                raise ValueError(text) from None
        return keys, value

    def __init__(self, tasks):
        super().__init__([{**task, "value": ast.literal_eval(task["data"])} for task in tasks])

    def check(self, task, answer):
        try:
            keys, value = self.follow(task, answer)
        except ValueError:
            return False
        goal_keys, goal = self.follow(task, task["path"])
        return value == goal and type(value) is type(goal) and len(keys) == len(goal_keys)


# --- Scope Trace ----------------------------------------------------------------
SCOPES = ("local", "enclosing", "global", "builtin", "nothing")


class Scopes(Tasks):
    """A task is {"code", "line", "name", "answer"}; the answer is one of SCOPES."""

    def check(self, task, answer):
        return answer == task["answer"]


# --- Error Trainer ---------------------------------------------------------------
ERRORS = ("NameError", "TypeError", "ValueError", "SyntaxError", "ZeroDivisionError")
MORE_ERRORS = ("IndexError", "KeyError", "AttributeError", "IndentationError", "UnboundLocalError")


class Errors(Tasks):
    """Three questions about every program that crashes: which line, which error, which repair.

    crash is judge.crash. A repair replaces the line "at"; without it, the line that crashes.
    """

    STEPS = ("line", "kind", "fix")

    def __init__(self, programs: list[dict], seed: int, crash, order: int = 99):
        dice, tasks = random.Random(seed), []
        pool = ERRORS + (MORE_ERRORS if order >= 4 else ())
        for spec in programs:
            line, kind, message = crash(spec["code"])
            kinds = [kind, *dice.sample([other for other in pool if other != kind], 3)]
            fixes = spec["fixes"][:]
            dice.shuffle(kinds)
            dice.shuffle(fixes)
            found = {"spec": spec, "line": line, "kind": kind, "message": message}
            lines = list(range(1, spec["code"].count("\n") + 2))
            for step, options, answer in (
                ("line", lines, line),
                ("kind", kinds, kind),
                ("fix", fixes, spec["fixes"][0]),
            ):
                tasks.append({**found, "step": step, "options": options, "answer": answer})
        super().__init__(tasks)

    def check(self, task, answer):
        return answer == task["answer"]

    @staticmethod
    def repaired(spec: dict, line: int) -> str:
        """The program with the right repair in its place."""
        lines = spec["code"].split("\n")
        lines[spec.get("at", line) - 1] = spec["fixes"][0]
        return "\n".join(lines)


# --- Call Stack -------------------------------------------------------------------
def calls(code: str, call: str, function: str) -> list[dict]:
    """Every call and return of a recursive function, in order, with the tower of frames at that moment."""
    events, tower = [], []

    def tracer(frame, event, arg):
        if frame.f_code.co_name != function or frame.f_code.co_filename != "stack":
            return None
        if event == "call":
            values = [
                show(frame.f_locals[name]) for name in frame.f_code.co_varnames[: frame.f_code.co_argcount]
            ]
            events.append({"kind": "call", "value": ", ".join(values), "tower": tower[:]})
            tower.append(", ".join(values))
        elif event == "return":
            events.append({"kind": "return", "value": show(arg), "tower": tower[:]})
            tower.pop()
        return tracer

    space, old = {}, sys.gettrace()
    exec(compile(code, "stack", "exec"), space)
    sys.settrace(tracer)
    try:
        eval(call, space)
    finally:
        sys.settrace(old)
    return events


class Stack(Tasks):
    """The first call is given. The player names every further argument and every return value."""

    def __init__(self, rounds: list[dict]):
        tasks = []
        for spec in rounds:
            events = calls(spec["code"], spec["call"], spec["function"])
            tasks += [{**event, "spec": spec} for event in events[1:]]
        super().__init__(tasks)

    def check(self, task, answer):
        return same_answer(answer, task["value"])


# --- Flowchart Builder ---------------------------------------------------------------
class Flow:
    """Blocks go into the empty places of a flowchart. A wrong test costs a life."""

    def __init__(self, spec: dict, seed: int):
        self.spec, self.nodes = spec, spec["nodes"]
        self.slots = [n for n in self.nodes if not n.get("fixed")]
        self.blocks = self.slots[:]
        self.placed = list(range(len(self.slots)))  # index into blocks for every slot
        self.lives, self.solved, self.right = 3, False, 0
        dice = random.Random(seed)
        while len(self.wrong()) < len(self.slots):  # no block starts in its right place
            dice.shuffle(self.blocks)

    @property
    def over(self) -> bool:
        return self.solved or self.lives <= 0

    @property
    def won(self) -> bool:
        return self.solved

    def turn(self, slot: int, step: int) -> None:
        """Swap the block in this place with the next one, so every block is always used once."""
        other = (slot + step) % len(self.slots)
        self.placed[slot], self.placed[other] = self.placed[other], self.placed[slot]

    def swap(self, first: int, second: int) -> None:
        self.placed[first], self.placed[second] = self.placed[second], self.placed[first]

    def wrong(self) -> list[int]:
        return [i for i, slot in enumerate(self.slots) if self.blocks[self.placed[i]]["text"] != slot["text"]]

    def test(self) -> int:
        """The number of wrong blocks."""
        count = len(self.wrong())
        self.solved = count == 0
        self.right = len(self.slots) - count
        if count:
            self.lives -= 1
        return count


# --- Line Puzzle -----------------------------------------------------------------------
class Lines:
    """Shuffled lines without their indentation. The output of the built program decides."""

    def __init__(self, code: str, seed: int):
        self.code, self.lives, self.solved = code, 3, False
        lines = [line for line in code.split("\n") if line.strip()]
        dice = random.Random(seed)
        self.lines = [line.strip() for line in lines]
        while len(set(self.lines)) > 1 and self.lines == [line.strip() for line in lines]:
            dice.shuffle(self.lines)
        self.indents = [0] * len(self.lines)

    @property
    def over(self) -> bool:
        return self.solved or self.lives <= 0

    @property
    def won(self) -> bool:
        return self.solved

    def move(self, row: int, step: int) -> int:
        other = max(0, min(len(self.lines) - 1, row + step))
        for items in (self.lines, self.indents):
            items[row], items[other] = items[other], items[row]
        return other

    def indent(self, row: int, step: int) -> None:
        self.indents[row] = max(0, min(4, self.indents[row] + step))

    @property
    def program(self) -> str:
        return "\n".join("    " * n + line for n, line in zip(self.indents, self.lines, strict=True))

    def judge(self, output: str, wanted: str) -> bool:
        self.solved = output.strip() == wanted.strip()
        if not self.solved:
            self.lives -= 1
        return self.solved
