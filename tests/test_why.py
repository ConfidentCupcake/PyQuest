"""The page that explains a wrong answer, and the search for the likely mistake."""

import random

import pygame
import pytest
from helpers import press, type_text, wait_for

from pyquest.games import judge, mistakes
from pyquest.games.rules import question_right
from pyquest.states.drill import DrillState
from pyquest.states.glossary import GlossaryState
from pyquest.states.games import GAMES
from pyquest.states.watch import WatchState
from pyquest.states.why import WhyState

LIST = "a = [3, 1]\nb = a\nb.append(2)\nprint(a)"


def ask(kind, code, answer=None) -> dict:
    return {"id": code, "kind": kind, "code": code, "answer": answer or judge.run(code, kind), "why": {}}


@pytest.mark.parametrize(
    "kind, code, given, name",
    [
        ("value", "2 + 3 * 4", "20", "left_to_right"),
        ("value", "10 - 4 - 3", "9", "right_to_left"),
        ("value", "(2 + 3) * 4 - 1", "15", "right_to_left"),
        ("value", "9 / 3", "3", "float_wanted"),
        ("value", "9 // 3", "3.0", "int_wanted"),
        ("value", "7 / 2", "3", "div_floor"),
        ("value", "17 // 5", "3.4", "floor_div"),
        ("value", "-7 // 2", "-3", "floor_cut"),
        ("value", "17 % 5", "3", "mod_div"),
        ("value", "round(2.5)", "3", "round_up"),
        ("value", '"python"[1:4]', "yth", "needs_quotes"),
        ("value", '"python"[1:4]', "'ytho'", "slice_end"),
        ("value", "[4, 5, 6][1]", "4", "index_from_one"),
        ("value", "3 > 2", "true", "capital"),
        ("value", "3 > 2", "False", "opposite"),
        ("value", "5 >= 5", "False", "boundary"),
        ("prints", 'print("Ab")', "ab", "capital"),
        ("value", "list(range(3))", "[0, 1, 2, 3]", "range_end"),
        ("value", "list(range(3))", "[1, 2, 3]", "range_start"),
        ("value", "3 > 2", "", "nothing"),
        ("prints", 'print("3" + "4")', "7", "digits_added"),
        ("prints", 'print("ab")', '"ab"', "no_quotes"),
        ("prints", 'print("a", "b")', "ab", "spaces"),
        ("prints", LIST, "[3, 1]", "copied"),
        ("prints", 'n = "a"\nn.upper()\nprint(n)', "A", "text_in_place"),
        ("prints", "a = [2, 1]\nprint(a.sort())", "[1, 2]", "list_returns"),
        ("prints", 'def f():\n    print("A")\n\nprint("B")', "A\nB", "def_runs"),
        ("prints", "x = 1\n\ndef f():\n    x = 2\n\nf()\nprint(x)", "2", "local_is_global"),
        ("prints", "x = 1\nx += 2\nprint(x)", "2", "assign_only"),
        ("prints", "x = 7\nif x > 5:\n    print(1)\nelif x > 6:\n    print(2)", "1\n2", "elif_is_if"),
        ("prints", "print(5)", "NameError", "no_error"),
        ("type", "3 / 1", "double", "type_name"),
        ("error", "print(x)", "5", "error_name"),
        ("value", "2 + 2", "77", None),
    ],
)
def test_typical_mistakes_are_recognised(kind, code, given, name):
    assert mistakes.find(ask(kind, code), given) == name


def test_steps_work_out_one_part_after_the_other():
    assert judge.steps("2 + 3 * 4") == ["2 + 3 * 4", "2 + 12", "14"]
    assert judge.steps('print(len("ab") + 1)') == ['print(len("ab") + 1)', "print(2 + 1)", "print(3)"]
    assert judge.steps("x = 3\nx + 1") == []
    assert judge.steps("[n * 2 for n in [1, 2]]")[-1] == "[2, 4]"


def test_endless_changes_are_stopped():
    assert judge.run("n = 1\nwhile n > 0:\n    n += 1\nprint(n)", "prints") is None
    assert (
        judge.run("while True:\n    try:\n        pass\n    except Exception:\n        pass", "prints")
        is None
    )


def test_every_question_can_be_explained(course):
    """Every likely mistake of every question ends quickly and never counts a right answer as wrong."""
    for question in course.questions.values():
        if question["kind"] == "text":
            continue
        assert question_right(question, judge.run(question["code"], question["kind"]) or question["answer"])
        judge.steps(question["code"])
        mistakes.find(question, "something else")
        new = judge.similar(question, random.Random(1))
        if new:
            assert new["code"] != question["code"]
            assert judge.run(new["code"], new["kind"]) == new["answer"]


def test_the_way_through_the_page(app, language):
    app.texts.language = language
    chapter = app.course.by_id["gym"]
    app.push(state := DrillState(app, chapter))
    press(app, pygame.K_RETURN)
    state.round.tasks[0] = question = next(q for q in chapter.drills if q["code"] == "2 + 3 * 4")
    type_text(app, "20")
    press(app, pygame.K_RETURN, pygame.K_TAB)
    why = app.states[-1]
    assert isinstance(why, WhyState) and why.mistake == "left_to_right"
    assert app.texts.t("wrong_left_to_right") in why.explanation() and "`2 + 12`" in why.explanation()
    press(app, pygame.K_F8)
    assert isinstance(app.states[-1], GlossaryState) and app.states[-1].word["term"] == "precedence"
    press(app, pygame.K_ESCAPE, pygame.K_F9)
    assert isinstance(app.states[-1], WatchState)
    wait_for(app, lambda: app.states[-1].steps)
    assert app.states[-1].out == "14\n"
    press(app, pygame.K_ESCAPE, pygame.K_RETURN)
    assert why.asking and why.question["code"] != question["code"]
    press(app, pygame.K_F8)
    assert app.states[-1] is why  # no glossary while a question is open
    type_text(app, why.question["answer"])
    press(app, pygame.K_RETURN)
    assert why.right and not why.asking
    points = state.round.right, state.round.lives
    press(app, pygame.K_ESCAPE)
    assert app.states[-1] is state and state.feedback and (state.round.right, state.round.lives) == points


def test_every_question_fits_on_the_page(app, language):
    app.texts.language = language
    app.push(why := WhyState(app, ask("value", "1 + 1"), "3"))
    for chapter in app.course.chapters:
        for question in chapter.drills:
            why.others = chapter.drills
            why.show(question, "x")
            app.frame([], 0.016)
            assert why.places()[3] < 200, question
            assert why.next or question["kind"] == "text", question


def test_weights_and_slices_explain_mistakes_too(app):
    app.push(state := GAMES["weight"](app, app.course.by_id["gym"]))
    press(app, pygame.K_RETURN)
    state.round.tasks[0] = "2 + 3 * 4"
    state.load = [20]
    press(app, pygame.K_RETURN, pygame.K_TAB)
    assert app.states[-1].mistake == "left_to_right"
    app.pop()
    app.push(state := GAMES["slice"](app, app.course.by_id["market"]))
    press(app, pygame.K_RETURN)
    state.round.tasks[0] = {"data": ["a", "b", "c", "d"], "slice": "1:2"}
    state.marked = {1, 2}
    press(app, pygame.K_RETURN, pygame.K_TAB)
    assert app.states[-1].mistake == "slice_end"


def test_a_traced_program_can_be_watched_only_after_its_last_question(app):
    app.push(state := GAMES["trace"](app, app.course.by_id["bank"]))
    press(app, pygame.K_RETURN)
    tasks = state.round.tasks
    for place, task in enumerate(tasks):
        last = place + 1 == len(tasks) or tasks[place + 1]["code"] != task["code"]
        type_text(app, str(task["value"]))
        press(app, pygame.K_RETURN)
        assert bool(state.program) == last
        press(app, pygame.K_RETURN)
