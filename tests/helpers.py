"""Small helpers for tests that play the game."""

import ast
import time

import pygame

from pyquest.games import crafts, rules


def key(code: int, mod: int = 0) -> pygame.event.Event:
    """A key press, as pygame would deliver it."""
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=mod)


def press(app, *codes, mod: int = 0) -> None:
    for code in codes:
        app.frame([key(code, mod)], 0.016)


def type_text(app, text: str) -> None:
    app.frame([pygame.event.Event(pygame.TEXTINPUT, text=c) for c in text], 0.016)


def wait_for(app, condition, seconds: float = 20.0) -> None:
    """Let the game run until condition() is true, for example until a program has ended."""
    end = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < end, "this took too long"
        app.frame([], 0.016)
        time.sleep(0.005)


def go(app, state, name: str, goal, before: int, after: int) -> None:
    """Press a key until the thing that is chosen is the right one."""
    while getattr(state, name) != goal:
        press(app, before if getattr(state, name) > goal else after)


def memory(app, state, task):
    game = state.round
    first = next(n for n in range(len(game.cards)) if game.cards[n][0] not in game.found)
    second = next(
        n for n in range(len(game.cards)) if n != first and game.cards[n][0] == game.cards[first][0]
    )
    for place in (first, second):
        go(app, state, "aim", place, pygame.K_LEFT, pygame.K_RIGHT)
        press(app, pygame.K_RETURN)


def lamp(app, state, task):
    for name in crafts.Lamp.fewest(task):
        go(app, state, "aim", state.switches.index(name), pygame.K_LEFT, pygame.K_RIGHT)
        press(app, pygame.K_SPACE)
    press(app, pygame.K_RETURN)


def typed(answer):
    def write(app, state, task):
        type_text(app, answer(task))
        press(app, pygame.K_RETURN)

    return write


def wheels(app, state, task):
    for number, word in enumerate(task["answer"]):
        go(app, state, "wheel", number, pygame.K_LEFT, pygame.K_RIGHT)
        while state.words[number] != word:
            press(app, pygame.K_DOWN)
    press(app, pygame.K_RETURN)


def choose(app, state, task):
    press(app, *[pygame.K_DOWN] * task["options"].index(task["answer"]), pygame.K_RETURN)


def cut(app, state, task):
    for place in sorted(crafts.Tokens.cuts(task)):
        go(app, state, "aim", place, pygame.K_LEFT, pygame.K_RIGHT)
        press(app, pygame.K_SPACE)
    press(app, pygame.K_RETURN)


def tree(app, state, task):
    game = state.round
    place = next(n for n, node in enumerate(game.nodes) if node not in game.done and game.ready(node))
    go(app, state, "aim", place, pygame.K_LEFT, pygame.K_RIGHT)
    press(app, pygame.K_RETURN)


def wrap(app, state, task):
    for goal, name in enumerate(task["order"]):
        go(app, state, "row", state.order.index(name), pygame.K_UP, pygame.K_DOWN)
        while state.row != goal:
            press(app, pygame.K_UP, mod=pygame.KMOD_SHIFT)
    press(app, pygame.K_RETURN)


def sorting(app, state, task):
    for place in state.round.todo[0]:
        go(app, state, "aim", place, pygame.K_LEFT, pygame.K_RIGHT)
        press(app, pygame.K_SPACE)


def signal(app, state, task):
    first, last = task["guard"]
    go(app, state, "row", first, pygame.K_UP, pygame.K_DOWN)
    press(app, pygame.K_SPACE)
    go(app, state, "row", last, pygame.K_UP, pygame.K_DOWN)
    press(app, pygame.K_RETURN)


def commands(app, state, task):
    for line in task["solution"] if isinstance(task["solution"], list) else [task["solution"]]:
        type_text(app, line)
        press(app, pygame.K_RETURN)


def rebuild(app, state, task):
    """Put every part of the window in its place."""
    for number, widget in enumerate(task["widgets"]):
        row, column, span = widget["at"]
        way = pygame.K_DOWN if row > number else pygame.K_UP
        press(app, *[way] * abs(row - number), *[pygame.K_RIGHT] * column, *[pygame.K_SPACE] * (span - 1))
        press(app, pygame.K_TAB)
    press(app, pygame.K_RETURN)


crafts_keys = {
    "window": rebuild,
    "routes": choose,
    "tidy": choose,
    "memory": memory,
    "labels": lambda app, state, task: press(
        app, pygame.K_LEFT if crafts.name_problem(task) else pygame.K_RIGHT
    ),
    "lamp": lamp,
    "dial": typed(lambda task: task),
    "disguise": wheels,
    "pipe": wheels,
    "relay": wheels,
    "family": choose,
    "repair": choose,
    "shelf": typed(crafts.Shelf.shortest),
    "tokens": cut,
    "tree": tree,
    "paint": lambda app, state, task: press(app, pygame.K_1 + crafts.KINDS.index(task["kind"])),
    "wrap": wrap,
    "sorting": sorting,
    "signal": signal,
    "git": commands,
    "detective": commands,
}


def solve(app, state) -> None:
    """Answer the current task correctly, with real key presses."""
    name, task = state.name.removeprefix("endless_"), getattr(state.round, "task", None)
    if name in ("drill", "boss"):
        type_text(app, task["answer"].replace("\n", " "))
        press(app, pygame.K_RETURN)
    elif name == "sorter":
        goal = rules.TYPES.index(state.round.type_of(state.round.value))
        press(
            app,
            *[pygame.K_RIGHT if goal > state.round.lane else pygame.K_LEFT] * abs(goal - state.round.lane),
        )
        press(app, pygame.K_DOWN)
    elif name == "weight":
        rest = float(rules.evaluate(ast.parse(task, mode="eval")))
        for plate in sorted(rules.PLATES, reverse=True):
            while rest >= plate:
                while rules.PLATES[state.plate] != plate:
                    press(app, pygame.K_RIGHT)
                press(app, pygame.K_UP)
                rest -= plate
        press(app, pygame.K_RETURN)
    elif name in ("trace", "stack"):
        type_text(app, str(task["value"]))
        press(app, pygame.K_RETURN)
    elif name == "path":
        type_text(app, task["path"])
        press(app, pygame.K_RETURN)
    elif name == "slice":
        for position in state.round.wanted(task):
            while state.aim != position:
                press(app, pygame.K_RIGHT)
            press(app, pygame.K_SPACE)
        press(app, pygame.K_RETURN)
    elif name == "errors":
        press(app, *[pygame.K_DOWN] * task["options"].index(task["answer"]), pygame.K_RETURN)
    elif name == "scope":
        press(app, *[pygame.K_DOWN] * rules.SCOPES.index(task["answer"]), pygame.K_RETURN)
    elif name == "flow":
        flow = state.round
        flow.placed = [next(i for i, block in enumerate(flow.blocks) if block is slot) for slot in flow.slots]
        press(app, pygame.K_RETURN)
    elif name in crafts_keys:
        crafts_keys[name](app, state, task)
    elif name == "lines":
        for goal, line in enumerate(state.spec["code"].split("\n")):
            lines, indent = state.round, (len(line) - len(line.lstrip())) // 4
            at = next(i for i in range(goal, len(lines.lines)) if lines.lines[i] == line.strip())
            while state.row != at:
                press(app, pygame.K_DOWN)
            for _ in range(at - goal):
                press(app, pygame.K_UP, mod=pygame.KMOD_SHIFT)
            press(app, *[pygame.K_LEFT] * lines.indents[goal], *[pygame.K_RIGHT] * indent)
        press(app, pygame.K_RETURN)
        wait_for(app, lambda: not state.process)
