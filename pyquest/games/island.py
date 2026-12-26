"""Rules of the four games on the island, without any drawing."""

from pyquest.games.crafts import Choice
from pyquest.games.rules import Tasks

STEPS = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1)}


# --- the maze -------------------------------------------------------------------------------------
def find(maze: list[str], letter: str) -> tuple[int, int]:
    return next((row.index(letter), y) for y, row in enumerate(maze) if letter in row)


def walk(maze: list[str], way) -> tuple[list[tuple[int, int]], str]:
    """Follow a way such as "RRD" from S to G. Returns the places and what went wrong, or ""."""
    x, y = find(maze, "S")
    places = [(x, y)]
    if not isinstance(way, str) or any(letter not in STEPS for letter in way):
        return places, "strange"
    for letter in way[:2000]:
        dx, dy = STEPS[letter]
        x, y = x + dx, y + dy
        if not (0 <= y < len(maze) and 0 <= x < len(maze[y])) or maze[y][x] == "#":
            return places, "wall"
        places.append((x, y))
    return places, "" if (x, y) == find(maze, "G") else "short"


def shortest(maze: list[str]) -> int:
    """The number of steps of the shortest way."""
    start, goal = find(maze, "S"), find(maze, "G")
    seen, edge, count = {start}, [start], 0
    while goal not in seen:
        count += 1
        edge = [
            (x + dx, y + dy)
            for x, y in edge
            for dx, dy in STEPS.values()
            if 0 <= y + dy < len(maze) and 0 <= x + dx < len(maze[y + dy]) and maze[y + dy][x + dx] != "#"
        ]
        edge = [place for place in dict.fromkeys(edge) if place not in seen]
        seen.update(edge)
    return count


# --- the window -----------------------------------------------------------------------------------
COLUMNS, ROWS = 3, 6


class Rebuild(Tasks):
    """Put the widgets of a window into the grid, so that it looks like the model.

    A widget is {"kind", "name", "text", "at": [row, column, columnspan]}. At first they lie in one
    column, one below the other, in the order of the list.
    """

    def __init__(self, tasks: list[dict]):
        super().__init__(tasks)
        self.unpack()

    def unpack(self) -> None:
        self.at = [[row, 0, 1] for row in range(len(self.task["widgets"]))] if not self.over else []

    def next(self) -> None:
        super().next()
        self.unpack()

    def change(self, number: int, down: int = 0, right: int = 0, wider: bool = False) -> bool:
        """Move a widget, or let it cover one column more. Returns whether that was possible."""
        row, column, span = self.at[number]
        if wider:
            self.at[number] = [row, column, span % (COLUMNS - column) + 1]
            return COLUMNS - column > 1
        row, column = row + down, column + right
        if not (0 <= row < ROWS and 0 <= column <= COLUMNS - span):
            return False
        self.at[number] = [row, column, span]
        return True

    def check(self, task, answer) -> bool:
        return [list(at) for at in answer] == [widget["at"] for widget in task["widgets"]]

    @staticmethod
    def line(widget: dict, at: list[int]) -> str:
        """The line of tkinter for a widget at this place."""
        row, column, span = at
        return f"{widget['name']}.grid(row={row}, column={column}" + (
            f", columnspan={span})" if span > 1 else ")"
        )


# --- addresses --------------------------------------------------------------------------------------
def fits(rule: str, path: str) -> bool:
    """Does an address such as /tea/7 belong to a rule such as /tea/<int:number>?"""
    want, have = rule.split("/"), path.split("/")
    if len(want) != len(have):
        return False
    for part, text in zip(want, have, strict=True):
        if part.startswith("<int:"):
            if not text.isdigit():
                return False
        elif part.startswith("<"):
            if not text:
                return False
        elif part != text:
            return False
    return True


def answering(routes: list[list[str]], request: str) -> str:
    """The function that answers a request such as "GET /tea", or "404" or "405".

    routes holds [rule, methods, function]. Fixed parts of an address go before variable ones.
    """
    method, path = request.split(" ")
    found = [route for route in routes if fits(route[0], path.split("?")[0])]
    if not found:
        return "404"
    found = [route for route in found if method in route[1].split()]
    if not found:
        return "405"
    return min(found, key=lambda route: (route[0].count("<"), route[0].count("<") - route[0].count("<int:")))[
        2
    ]


def route_code(routes: list[list[str]]) -> str:
    """The program that belongs to these routes."""
    parts = []
    for rule, methods, function in routes:
        values = [part.strip("<>").split(":")[-1] for part in rule.split("/") if part.startswith("<")]
        more = "" if methods == "GET" else f", methods={methods.split()!r}"
        parts.append(f'@app.route("{rule}"{more})\ndef {function}({", ".join(values)}): ...')
    return "\n\n".join(parts)


def route_tasks(spec: dict) -> list[dict]:
    names = [route[2] for route in spec["routes"]]
    return [
        {
            "code": route_code(spec["routes"]),
            "ask": ask,
            "options": [*names, "404", "405"],
            "answer": answering(spec["routes"], ask),
        }
        for ask in spec["asks"]
    ]


# --- tidying up --------------------------------------------------------------------------------------
class Tidy(Choice):
    """A messy program that gets better with every task. Every option replaces the same lines."""

    LIVES = 2  # there are only a few tasks, and two or three answers each


def tidy_tasks(spec: dict, dice=None) -> list[dict]:
    """The steps of one program: the code before, the lines to replace, and the options."""
    code, tasks = spec["code"], []
    for step in spec["changes"]:
        options = [step["new"], *[other["code"] for other in step["others"]]]
        before = code[: code.index(step["old"])]
        first = before.count("\n") + 1
        task = {
            "code": code,
            "lines": (first, first + step["old"].count("\n")),
            "options": options,
            "answer": step["new"],
            "notes": {other["code"]: other.get("note") for other in step["others"]},
            "old": step["old"],
            "why": step["why"],
        }
        if dice:
            dice.shuffle(options)
        tasks.append(task)
        code = code.replace(step["old"], step["new"], 1)
    return tasks
