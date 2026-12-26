"""Watching a program run line by line."""

import pygame
from helpers import press, type_text, wait_for

from pyquest.content import Code
from pyquest.states.lesson import LessonState
from pyquest.states.project import ProjectState
from pyquest.states.watch import WatchState

LOOP = "total = 0\nfor n in [1, 2]:\n    total += n\nif total > 5:\n    print('big')\nprint(total)"
RECURSION = "def count(n):\n    if n == 0:\n        return 0\n    return 1 + count(n - 1)\n\nprint(count(2))"


def watch(app, code, inputs=()) -> WatchState:
    app.push(state := WatchState(app, code, inputs))
    wait_for(app, lambda: not state.messages)
    app.frame([], 0.016)
    return state


def stories(app, state) -> list[str]:
    found = []
    for number in range(len(state.steps)):
        state.number = number
        app.frame([], 0.016)
        found.append(state.story())
    return found


def test_a_loop_is_told_step_by_step(app, language):
    app.texts.language = language
    state = watch(app, LOOP)
    assert [step["line"] for step in state.steps] == [1, 2, 3, 2, 3, 2, 4, 6, 0]
    assert state.out == "3\n" and state.steps[-1]["frames"] == [["", {"total": "3", "n": "2"}]]
    told = stories(app, state)
    assert "`n`" in told[2] and "`1`" in told[2]
    assert app.texts.t("watch_loop_end") in told[6]
    assert app.texts.t("watch_if_no") in told[7]
    assert app.texts.t("watch_printed", text="3") in told[8] and app.texts.t("watch_end") in told[8]


def test_every_call_has_a_box_of_its_own(app):
    state = watch(app, RECURSION)
    deepest = max(state.steps, key=lambda step: len(step["frames"]))
    assert [name for name, _ in deepest["frames"]] == ["", "count(n=2)", "count(n=1)", "count(n=0)"]
    told = " ".join(stories(app, state))
    for value in range(3):
        assert app.texts.t("watch_back", name="count", value=value) in told


def test_errors_inputs_and_endless_programs(app):
    state = watch(app, "numbers = [1]\nprint(numbers[3])")
    assert "IndexError" in state.error and app.texts.errors["en"]["IndexError"] in stories(app, state)[-1]
    assert "SyntaxError" in watch(app, "print('a'").error
    state = watch(app, "name = input('Name? ')\nprint('Hi', name)", ["Mia"])
    assert state.out == "Name? Mia\nHi Mia\n" and not state.error
    assert "EOFError" in watch(app, "input()").error
    state = watch(app, "n = 0\nwhile True:\n    n += 1")
    assert state.cut and len(state.steps) == 600
    state = watch(app, "try:\n    1 / 0\nexcept Exception as e:\n    x = 1")
    assert not state.error


def test_keys_go_forwards_and_backwards(app):
    state = watch(app, LOOP)
    press(app, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_DOWN)
    assert state.number == 3
    press(app, pygame.K_LEFT)
    assert state.number == 2
    press(app, pygame.K_END, pygame.K_RIGHT)
    assert state.number == len(state.steps) - 1
    press(app, pygame.K_SPACE)  # plays from the start
    for _ in range(300):
        app.frame([], 0.1)
    assert state.number == len(state.steps) - 1 and not state.playing
    press(app, pygame.K_ESCAPE)
    assert state not in app.states


def test_a_long_program_keeps_the_current_line_in_view(app):
    code = "\n".join(f"value_{n} = {n}" for n in range(60))
    state = watch(app, code)
    for number in (0, 30, 59, 60):
        state.number = number
        app.frame([], 0.016)
        line = state.step["line"] or 60
        assert state.first_line() < line <= state.first_line() + 17
        assert number == 0 or any(fresh for *_, fresh in state.visible())


def test_f9_in_a_lesson_only_after_the_guess(app):
    chapter = app.course.by_id["school"]
    for lesson in chapter.lessons:
        for number, page in enumerate(lesson.pages):
            if any(isinstance(b, Code) and b.mode == "predict" for b in page):
                app.push(state := LessonState(app, chapter, lesson))
                state.page = state.names.index("how") + number
                while state.waiting and not state.waiting.asks:
                    press(app, pygame.K_RETURN)
                    wait_for(app, lambda s=state: not s.waiting or s.waiting.asks or not s.waiting.process)
                before = state.watchable
                if not before:
                    press(app, pygame.K_F9)
                assert app.states[-1] is state  # no peeking
                type_text(app, "x")
                press(app, pygame.K_RETURN)
                wait_for(app, lambda s=state, b=before: s.watchable and s.watchable is not b)
                press(app, pygame.K_F9)
                assert isinstance(app.states[-1], WatchState)
                return
    raise AssertionError("no example to predict")


def test_f9_in_a_project_uses_the_typed_answers(app):
    chapter = app.course.by_id["gym"]
    app.push(state := ProjectState(app, chapter.projects[0], chapter))
    press(app, pygame.K_F9)
    assert app.states[-1] is state and app.texts.t("watch_input") in state.side_text()[0]
    press(app, pygame.K_F5)
    for answer in ("70", "1.75"):
        type_text(app, answer)
        press(app, pygame.K_RETURN)
    wait_for(app, lambda: not state.process)
    press(app, pygame.K_F9)
    watching = app.states[-1]
    wait_for(app, lambda: not watching.messages)
    assert "70" in watching.out and not watching.error
