"""Rules of the games that exist in only one building, and of Memory. Nothing here draws anything."""

import ast
import contextlib
import io
import itertools
import keyword
import posixpath
import random
import sqlite3
import tokenize

from pyquest.games.rules import Tasks


def pick(items: list, count: int, seed: int | None) -> list:
    """Some of the items in a new order; another seed brings other ones. None keeps the order."""
    items = items[:]
    if seed is not None:
        random.Random(seed).shuffle(items)
    return items[:count]


# --- Memory ------------------------------------------------------------------------------------
class Memory:
    """Cards with code and cards with its value. Two cards that belong together stay open."""

    PAIRS, MOST = 6, 7  # so many wrong pairs are allowed

    def __init__(self, pairs: list, seed: int | None):
        chosen, seen = [], set()
        for code, value in pick(pairs, len(pairs), seed):
            if not {code, value} & seen and len(chosen) < self.PAIRS:
                chosen.append((code, value))
                seen |= {code, value}
        self.pairs = chosen
        self.cards = [(n, side, pair[side]) for n, pair in enumerate(chosen) for side in (0, 1)]
        self.cards = pick(self.cards, len(self.cards), seed)
        self.found, self.open, self.misses = set(), [], 0

    @staticmethod
    def pairs_of(drills: list[dict]) -> list:
        """Short questions of a building make good pairs."""
        asks = {"value": "{}", "type": "type({})"}
        pairs = [[asks[q["kind"]].format(q["code"]), q["answer"]] for q in drills if q["kind"] in asks]
        return [pair for pair in pairs if "\n" not in pair[0] and len(pair[0]) <= 24 and len(pair[1]) <= 16]

    @property
    def right(self) -> int:
        return len(self.found)

    @property
    def over(self) -> bool:
        return self.won or self.misses >= self.MOST

    @property
    def won(self) -> bool:
        return len(self.found) == len(self.pairs)

    def visible(self, place: int) -> bool:
        return place in self.open or self.cards[place][0] in self.found

    def turn(self, place: int) -> bool | None:
        """Turn a card. True or False when it was the second one, None otherwise."""
        if len(self.open) == 2 or self.visible(place):
            return None
        self.open.append(place)
        if len(self.open) < 2:
            return None
        first, second = (self.cards[n][0] for n in self.open)
        if first == second:
            self.found.add(first)
            self.open.clear()
        else:
            self.misses += 1
        return first == second

    def hide(self) -> None:
        self.open.clear()


# --- School: name tags --------------------------------------------------------------------------
def name_problem(name: str) -> str:
    """Why a name cannot be a variable: digit, space, sign or keyword. Empty if it is fine."""
    if keyword.iskeyword(name):
        return "keyword"
    if name.isidentifier():
        return ""
    if name[0].isdigit():
        return "digit"
    return "space" if " " in name else "sign"


class Labels(Tasks):
    COUNT = 14

    def __init__(self, names: list[str], seed: int | None):
        super().__init__(pick(names, self.COUNT, seed))

    def check(self, task, answer):
        return answer == (not name_problem(task))


# --- Workshop: switchboard -----------------------------------------------------------------------
class Lamp(Tasks):
    """Turn the lamp on, with as few switches up as possible. A task is a condition."""

    @staticmethod
    def names(condition: str) -> list[str]:
        found = {node.id for node in ast.walk(ast.parse(condition)) if isinstance(node, ast.Name)}
        return sorted(found, key=condition.index)

    @staticmethod
    def lit(condition: str, up: set) -> bool:
        return bool(eval(condition, {name: name in up for name in Lamp.names(condition)}))

    @classmethod
    def fewest(cls, condition: str) -> set:
        names = cls.names(condition)
        for count in range(len(names) + 1):
            for up in itertools.combinations(names, count):
                if cls.lit(condition, set(up)):
                    return set(up)
        raise ValueError(f"{condition} is never true")

    def check(self, task, answer):
        return self.lit(task, answer) and len(answer) == len(self.fewest(task))


# --- Bank: range safe ----------------------------------------------------------------------------
class Dial(Tasks):
    """The numbers are given. The answer is the range that makes them."""

    @staticmethod
    def numbers(text: str) -> list[int] | None:
        """The numbers of "range(2, 9, 3)", or None if this is not a range."""
        text = text.strip()
        try:
            node = ast.parse(text if text.startswith("range") else f"range({text})", mode="eval").body
            values = [ast.literal_eval(value) for value in node.args]
            if node.func.id != "range" or node.keywords or not all(type(v) is int for v in values):
                return None
            return list(range(*values)[:1000])
        except (SyntaxError, ValueError, TypeError, AttributeError):
            return None

    def check(self, task, answer):
        return self.numbers(answer) == self.numbers(task)


# --- wheels: Spy tower, Factory, Telegraph office ----------------------------------------------------
class Wheels(Tasks):
    """Some wheels with words on them. Every wheel has to stop at the right word."""

    def result(self, task, words: list[str]) -> str:
        """What this position of the wheels makes."""
        return " ".join(words)

    def wanted(self, task) -> str:
        return self.result(task, task["answer"])

    def check(self, task, answer):
        return self.result(task, answer) == self.wanted(task)


class Disguise(Wheels):
    """Two string methods turn one text into another."""

    def result(self, task, words):
        return repr(eval(repr(task["text"]) + "".join(words)))


class Pipe(Wheels):
    """The two halves of a comprehension."""

    @staticmethod
    def code(task, words) -> str:
        return f"[{words[0]} for n in {task['data']} if {words[1]}]"

    def result(self, task, words):
        try:
            return repr(eval(self.code(task, words)))
        except Exception as error:  # not every position of the wheels fits together
            return type(error).__name__


class Relay(Wheels):
    """Method, address and status code of a request."""


# --- one of several answers: Café, Toy shop --------------------------------------------------------
class Choice(Tasks):
    """A task has options and the one that is right."""

    def check(self, task, answer):
        return answer == task["answer"]


def family_tasks(spec: dict) -> list[dict]:
    """Which class does Python take this method from? spec["asks"] holds things such as "Kitten().purr"."""
    space = {}
    exec(spec["code"], space)
    names = [n.name for n in ast.parse(spec["code"]).body if isinstance(n, ast.ClassDef)]
    found = []
    for ask in spec["asks"]:
        owner, method = ask.split("().")
        line = [c.__name__ for c in space[owner].__mro__ if method in c.__dict__ and c is not object]
        found.append(
            {
                "code": spec["code"],
                "ask": f"{owner}().{method}()",
                "owner": owner,
                "options": [*names, "AttributeError"],
                "answer": line[0] if line else "AttributeError",
                "way": [c.__name__ for c in space[owner].__mro__[:-1]],
            }
        )
    return found


# --- Archive: file shelf ---------------------------------------------------------------------------
class Shelf(Tasks):
    """The way from one folder to a file. A task has the files, the folder "at" and the goal."""

    def check(self, task, answer):
        text = answer.strip().strip("'\"").replace("\\", "/")
        if not text or text.startswith("/") or ":" in text:
            return False
        way = posixpath.normpath(posixpath.join(task["at"], text))
        return way == posixpath.normpath(task["goal"])

    @staticmethod
    def shortest(task) -> str:
        return posixpath.relpath(task["goal"], task["at"])

    @staticmethod
    def rows(files: list[str]) -> list[tuple[int, str, str]]:
        """The tree of folders as (depth, name, whole path)."""
        found, seen = [], set()
        for file in sorted(files, key=lambda f: [(n < f.count("/"), p) for n, p in enumerate(f.split("/"))]):
            parts = file.split("/")
            for depth in range(len(parts)):
                path = "/".join(parts[: depth + 1])
                if path not in seen:
                    seen.add(path)
                    name = parts[depth] + ("/" if depth < len(parts) - 1 else "")
                    found.append((depth, name, path))
        return found


# --- Printing press: token conveyor -------------------------------------------------------------------
def tokens(line: str) -> list[tuple[int, int, int]]:
    """The tokens of a line as (type, start, end)."""
    skip = (tokenize.NEWLINE, tokenize.NL, tokenize.ENDMARKER, tokenize.INDENT, tokenize.DEDENT)
    return [
        (token.exact_type if token.type == tokenize.OP else token.type, token.start[1], token.end[1])
        for token in tokenize.generate_tokens(io.StringIO(line).readline)
        if token.type not in skip
    ]


class Tokens(Tasks):
    """Cut a line at every place where a new token begins. The answer is a set of columns."""

    @staticmethod
    def cuts(line: str) -> set[int]:
        return {start for _, start, _ in tokens(line)[1:]}

    def check(self, task, answer):
        return set(answer) == self.cuts(task)


# --- Clock tower: tree builder -------------------------------------------------------------------------
class Tree:
    """An expression grows to a tree. Every operation needs its two finished sides."""

    LIVES = 3

    def __init__(self, expressions: list[str]):
        self.expressions, self.place, self.lives, self.right, self.missed = expressions, 0, 3, 0, []
        self.total = sum(len(self.operations(text)) for text in expressions)
        self.start()

    @staticmethod
    def operations(text: str) -> list[ast.BinOp]:
        """All operations from left to right."""
        found = []

        def visit(node):
            if isinstance(node, ast.BinOp):
                visit(node.left)
                found.append(node)
                visit(node.right)

        visit(ast.parse(text, mode="eval").body)
        return found

    def start(self) -> None:
        if not self.over:
            self.nodes, self.done = self.operations(self.expressions[self.place]), []

    @property
    def text(self) -> str:
        return self.expressions[self.place]

    @property
    def over(self) -> bool:
        return self.lives <= 0 or self.place >= len(self.expressions)

    @property
    def won(self) -> bool:
        return self.lives > 0 and self.place >= len(self.expressions)

    def ready(self, node) -> bool:
        return all(side in self.done for side in (node.left, node.right) if isinstance(side, ast.BinOp))

    def build(self, number: int) -> bool | None:
        """Try to build one operation. None: it is there already."""
        node = self.nodes[number]
        if node in self.done:
            return None
        if self.ready(node):
            self.done.append(node)
            self.right += 1
            return True
        self.lives -= 1
        if self.text not in self.missed:
            self.missed.append(self.text)
        return False

    @property
    def complete(self) -> bool:
        return len(self.done) == len(self.nodes)

    def next(self) -> None:
        if self.complete:
            self.place += 1
            self.start()

    @staticmethod
    def depth(node) -> int:
        """The height above the numbers: 0 for a number itself."""
        return 1 + max(Tree.depth(node.left), Tree.depth(node.right)) if isinstance(node, ast.BinOp) else 0


# --- Lighthouse: colour painter ------------------------------------------------------------------------
KINDS = ("keyword", "name", "function", "string", "number", "comment")


def words(code: str) -> list[dict]:
    """Every word of a program with its kind and its place. Operators have no colour."""
    found, before, items = [], "", list(tokenize.generate_tokens(io.StringIO(code).readline))
    for token, after in itertools.pairwise(items):
        kind = {tokenize.STRING: "string", tokenize.NUMBER: "number", tokenize.COMMENT: "comment"}.get(
            token.type
        )
        if token.type == tokenize.NAME:
            called = after.string == "(" or before in ("def", "class")
            kind = "keyword" if keyword.iskeyword(token.string) else "function" if called else "name"
        if kind:
            row, column = token.start
            found.append({"word": token.string, "kind": kind, "row": row - 1, "column": column, "code": code})
        before = token.string
    return found


class Paint(Tasks):
    def __init__(self, codes: list[str]):
        super().__init__([word for code in codes for word in words(code)])

    def check(self, task, answer):
        return answer == task["kind"]


# --- Guild hall: wrapping station ------------------------------------------------------------------------
class Wrap(Tasks):
    """Decorators around a function. A task has the code, the function and the wanted order."""

    @staticmethod
    def program(task, order: list[str]) -> str:
        around = "".join(f"@{name}\n" for name in order)
        return f"{task['code']}\n\n{around}{task['function']}\n\nprint({task['call']})"

    @classmethod
    def output(cls, task, order: list[str]) -> str:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            exec(cls.program(task, order), {})
        return out.getvalue().rstrip()

    def check(self, task, answer):
        return self.output(task, answer) == self.output(task, task["order"])


# --- Toy shop: magic repair -----------------------------------------------------------------------------
def repair_task(spec: dict) -> dict:
    """The toy with a gap, the special methods to choose from, and the right one."""
    headers = [spec["fix"].split("\n")[0], *spec["others"]]
    return {**spec, "options": sorted(headers), "answer": headers[0]}


# --- Racetrack: sorting stage ---------------------------------------------------------------------------
def swaps(numbers: list[int], how: str) -> list[tuple[int, int]]:
    """Every swap of an algorithm, in its order, as pairs of positions."""
    numbers, found, count = numbers[:], [], len(numbers)

    def swap(first: int, second: int) -> None:
        numbers[first], numbers[second] = numbers[second], numbers[first]
        found.append((first, second))

    if how == "selection":
        for place in range(count):
            smallest = min(range(place, count), key=numbers.__getitem__)
            if smallest != place:
                swap(place, smallest)
    elif how == "bubble":
        for end in range(count - 1, 0, -1):
            for place in range(end):
                if numbers[place] > numbers[place + 1]:
                    swap(place, place + 1)
    else:
        for start in range(1, count):
            place = start
            while place and numbers[place - 1] > numbers[place]:
                swap(place - 1, place)
                place -= 1
    return found


class Sorting:
    """Sort by hand, exactly as the algorithm would do it. Every swap is one task."""

    LIVES = 3

    def __init__(self, rounds: list[dict]):
        self.rounds, self.place, self.lives, self.right, self.missed = rounds, 0, 3, 0, []
        self.total = sum(len(swaps(spec["numbers"], spec["how"])) for spec in rounds)
        self.start()

    def start(self) -> None:
        if self.place < len(self.rounds):
            spec = self.rounds[self.place]
            self.numbers, self.how = spec["numbers"][:], spec["how"]
            self.todo = swaps(self.numbers, self.how)

    @property
    def over(self) -> bool:
        return self.lives <= 0 or self.place >= len(self.rounds)

    @property
    def won(self) -> bool:
        return self.lives > 0 and self.over

    def swap(self, first: int, second: int) -> bool:
        first, second = sorted((first, second))
        if (first, second) != self.todo[0]:
            self.lives -= 1
            self.missed.append((self.how, self.numbers[:], self.todo[0]))
            return False
        self.numbers[first], self.numbers[second] = self.numbers[second], self.numbers[first]
        self.todo.pop(0)
        self.right += 1
        return True

    def next(self) -> None:
        if not self.todo:
            self.place += 1
            self.start()


# --- Train station: signal box --------------------------------------------------------------------------
class Signal(Tasks):
    """The lines that only one thread may run at a time, as (first, last), counted from 1."""

    def check(self, task, answer):
        return sorted(answer) == list(task["guard"])


# --- Warehouse: database detective ------------------------------------------------------------------------
class Detective(Tasks):
    """Questions that a query answers. A task has setup (the tables), ask and solution."""

    @staticmethod
    def query(setup: str, sql: str) -> tuple[list[str], list[tuple]]:
        """The names of the columns and the rows. The database exists only in memory, only for this."""
        db = sqlite3.connect(":memory:")
        try:
            db.executescript(setup)
            db.commit()
            db.execute("PRAGMA query_only = ON")
            db.set_authorizer(lambda what, *_: sqlite3.SQLITE_DENY if what == sqlite3.SQLITE_ATTACH else 0)
            steps = itertools.count()
            db.set_progress_handler(lambda: next(steps) > 200, 10_000)  # stop queries without an end
            found = db.execute(sql)
            return [column[0] for column in found.description or ()], found.fetchmany(200)
        finally:
            db.close()

    def check(self, task, answer):
        _, rows = self.query(task["setup"], answer)
        _, wanted = self.query(task["setup"], task["solution"])
        if "order by" in task["solution"].lower():
            return rows == wanted
        return sorted(rows, key=repr) == sorted(wanted, key=repr)
