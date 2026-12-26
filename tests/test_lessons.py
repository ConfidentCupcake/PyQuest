"""The six parts of a lesson: what for, how, line by line, mistakes, your turn, go deeper."""

import json
import subprocess
import sys

import pygame
import pytest
from helpers import press, wait_for

from pyquest.content import read_deeper
from pyquest.games.story import line_values
from pyquest.runner.python import HERE
from pyquest.states.lesson import Example, LessonState
from pyquest.states.parts import TRIES, EndPart, LinesPart, TurnPart, WhyPart
from pyquest.states.watch import WatchState
from pyquest.ui.editor import Editor
from pyquest.ui.rich import measure

ENTER = pygame.K_RETURN


def open_part(app, name: str, chapter: str = "school", lesson: str = "") -> LessonState:
    """A lesson that is open at the page with this name."""
    chapter = app.course.by_id[chapter]
    lesson = next(one for one in chapter.lessons if lesson in ("", one.id))
    app.push(state := LessonState(app, chapter, lesson))
    state.page = state.names.index(name) - 1 if name != "why" else 0
    if name != "why":
        state.turn(1)
    return state


def check(app, state, code: str) -> TurnPart:
    """Type a program into the exercise and let the game judge it."""
    part = state.part
    part.editor = Editor(code)
    wait_for(app, lambda: part.wanted and not part.asking)
    press(app, pygame.K_F5)
    wait_for(app, lambda: not part.messages)
    return part


# --- the texts ----------------------------------------------------------------------------------
def test_every_lesson_has_all_parts_in_order(app):
    order = ["why", "how", "lines", "mistakes", "turn", "end", "extra"]
    for chapter in app.course.chapters:
        for lesson in chapter.lessons:
            names = LessonState(app, chapter, lesson).names
            assert sorted(set(names), key=names.index) == order, f"{chapter.id}/{lesson.id}"
            assert list(names) == sorted(names, key=order.index)


def test_everything_in_the_parts_fits(app, language):
    app.texts.language = language
    bad = []
    for chapter in app.course.chapters:
        for lesson in chapter.lessons:
            state, place = LessonState(app, chapter, lesson), f"{chapter.id}/{lesson.id}"
            for part in filter(None, state.parts):
                if isinstance(part, WhyPart) and part.bubble().h > 190:
                    bad.append(f"{place}: the speech bubble is too high")
                elif isinstance(part, LinesPart):
                    box, notes = part.note_box(), state.pick(part.notes)
                    if max(measure(app, note, box.w - 8, part.note_size) for note in notes) > box.h:
                        bad.append(f"{place}: a note is too long")
                    if part.size < 6.5:
                        bad.append(f"{place}: the program has too many lines")
                    if (max(map(len, part.lines)) + 8) * state.char_width(part.size) > 396:
                        bad.append(f"{place}: a line of the program is too long")
                elif isinstance(part, TurnPart):
                    part.solution = True
                    editor, box = part.places()
                    if editor.h < 100:
                        bad.append(f"{place}: the task is too long")
                    if state.code_size(part.turn.solution, box.w - 14, box.h - 26, 7.5) < 5:
                        bad.append(f"{place}: the solution is too long")
                elif isinstance(part, EndPart):
                    title = f"{state.t('part_extra')}: {state.pick(part.title)}"
                    if len(title) * state.char_width(9) > 330:
                        bad.append(f"{place}: the title of the extra page is too long")
            for block in (block for page in state.pages for block in page):
                if isinstance(block, Example) and state.code_size(block.code.text, 406, 10**6) < 6:
                    bad.append(f"{place}: a line of code is too long")
    assert not bad, "\n" + "\n".join(bad)


def test_read_deeper():
    text = """# first
## why
[en] Because.
[de] Darum.
## lines
```py input=7
# not a heading
print(1)
```
[en]
- a comment
- one
[de]
- ein Kommentar
- eins
## mistakes
[en] **A.** a
[de] **A.** a
---
[en] **B.** b
[de] **B.** b
## turn
[en] Do it.
[de] Mach es.
```py starter
x = 1
```
```py solution input=3+4 input=5 needs=for+x,range
print(x)
```
## extra | More | Mehr
[en] End
[de] Ende
"""
    more = read_deeper(text)["first"]
    assert more.why == {"en": "Because.", "de": "Darum."} and more.title == {"en": "More", "de": "Mehr"}
    assert more.lines.text == "# not a heading\nprint(1)"
    assert more.notes == {"en": ["a comment", "one"], "de": ["ein Kommentar", "eins"]}
    assert len(more.mistakes) == 2 and len(more.extra) == 1
    assert more.turn.starter == "x = 1" and more.turn.solution == "print(x)"
    assert list(more.turn.needs) == ["for x", "range"]
    assert [list(given) for given in more.turn.inputs] == [["3 4"], ["5"]]


# --- line by line -------------------------------------------------------------------------------
def test_line_by_line_shows_one_note_after_the_other(app):
    state = open_part(app, "lines")
    part, page = state.part, state.page
    wait_for(app, lambda: part.values)
    press(app, pygame.K_UP)  # there is nothing above the first line
    assert part.at == 0 and state.page == page
    press(app, *[ENTER] * (len(part.rows) - 1))
    assert part.at == len(part.rows) - 1 and state.page == page
    press(app, pygame.K_LEFT)
    assert part.at == len(part.rows) - 2
    press(app, ENTER, ENTER)
    assert state.page == page + 1


def test_f9_plays_the_program_of_line_by_line(app):
    open_part(app, "lines")
    press(app, pygame.K_F9)
    assert isinstance(app.states[-1], WatchState)


def values_of(code: str) -> dict[int, str]:
    """What line by line shows beside a program that really ran."""
    job = json.dumps({"code": code, "inputs": [], "name": "main.py"})
    done = subprocess.run(
        [sys.executable, "-X", "utf8", str(HERE / "steps.py")],
        input=job,
        capture_output=True,
        encoding="utf-8",
        timeout=20,
    )
    answer = json.loads(done.stdout[done.stdout.index("@@PQ") + 4 :])
    return line_values(answer["steps"], answer["out"], code)


def test_values_stand_beside_their_lines():
    found = values_of("def double(n):\n    return n * 2\n\nx = double(4)\nprint(x)\nprint(double(5))")
    assert found == {1: "n = 4, 5", 2: "← 8 | 10", 4: "x = 8", 5: "→ 8", 6: "→ 10"}


def test_values_of_loops_objects_and_generators():
    assert values_of("for n in range(9):\n    x = n * 2")[1] == "n = 0, 1, 2, 3, 4, …, 8"
    boat = "class Boat:\n    def __init__(self):\n        self.crates = [1]\n\nboat = Boat()"
    assert values_of(boat)[5] == "boat = Boat(crates=[1])"
    numbers = "def count(top):\n    for n in range(top):\n        yield n\n\nprint(list(count(2)))"
    assert values_of(numbers)[1] == "top = 2"  # going on is not a new call
    assert "0x" not in values_of("def f():\n    pass\n\nx = [f, object()]")[4]


# --- your turn ----------------------------------------------------------------------------------
def test_the_exercise_accepts_the_solution_and_pays_once(app):
    state = open_part(app, "turn")
    part = check(app, state, state.lesson.deeper.turn.solution)
    assert part.solved and not part.tries
    points, page = app.save["xp"], state.page
    press(app, pygame.K_F5)
    wait_for(app, lambda: not part.messages)
    assert part.solved and app.save["xp"] == points
    press(app, ENTER)
    assert state.page == page + 1


def test_a_wrong_exercise_is_explained_and_shows_the_solution_later(app):
    state = open_part(app, "turn")
    for number in range(TRIES):
        press(app, pygame.K_F1)
        assert not state.part.solution, number
        part = check(app, state, "print('something else')")
        assert not part.solved and part.note
        app.frame([], 0.016)
    press(app, pygame.K_F1)
    assert part.solution
    app.frame([], 0.016)


def test_a_broken_exercise_names_the_error(app):
    state = open_part(app, "turn")
    part = check(app, state, "print(unknown_name)")
    assert not part.solved and "unknown_name" in part.note
    app.frame([], 0.016)


def test_the_right_output_is_not_enough(app):
    """Whoever only prints the answer has to use what the lesson is about."""
    chapter, lesson = next(
        (chapter, lesson)
        for chapter in app.course.chapters
        for lesson in chapter.lessons
        if lesson.deeper.turn.needs and not lesson.deeper.turn.inputs
    )
    state = open_part(app, "turn", chapter.id, lesson.id)
    wait_for(app, lambda: state.part.wanted)
    part = check(app, state, f"print({state.part.wanted[0]!r})")
    assert not part.solved and lesson.deeper.turn.needs[0] in part.note


def test_changing_a_solved_exercise_opens_it_again(app):
    state = open_part(app, "turn")
    part = check(app, state, state.lesson.deeper.turn.solution)
    app.frame([pygame.event.Event(pygame.TEXTINPUT, text="x")], 0.016)
    assert not part.solved
    page = state.page
    press(app, ENTER)  # now a new line again
    assert state.page == page


def test_an_exercise_can_be_skipped(app):
    state = open_part(app, "turn")
    page = state.page
    press(app, pygame.K_PAGEDOWN)
    assert state.page == page + 1
    press(app, pygame.K_LEFT)
    press(app, pygame.K_PAGEUP)
    assert state.page == page - 1


# --- the end ------------------------------------------------------------------------------------
@pytest.mark.parametrize("extra", [False, True])
def test_the_extra_pages_are_optional(app, extra):
    state = open_part(app, "end")
    key = f"school/{state.lesson.id}"
    if extra:
        press(app, pygame.K_DOWN, ENTER)
        assert state.names[state.page] == "extra" and key not in app.save["lessons"]
        while state in app.states:
            if state.waiting:
                example = state.waiting
                press(app, ENTER)
                wait_for(app, lambda example=example: example.done)
            else:
                press(app, ENTER)
    else:
        press(app, ENTER)
    assert state not in app.states and key in app.save["lessons"]


def test_programs_stop_when_the_lesson_is_left(app):
    state = open_part(app, "turn")
    part = state.part
    part.editor = Editor("while True:\n    pass")
    wait_for(app, lambda: part.wanted and not part.asking)
    press(app, pygame.K_F5)
    messages = part.messages
    press(app, pygame.K_ESCAPE)
    assert state not in app.states
    wait_for(app, lambda: not messages.running)
