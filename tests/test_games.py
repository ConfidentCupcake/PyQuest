"""Every mini-game: a perfect player wins, and a player who presses keys at random does not."""

import ast
import random

import pygame
import pytest
from helpers import key, press, solve, wait_for

from pyquest.games import rules
from pyquest.states.drill import BossState, DrillState
from pyquest.states.games import GAMES

CASES = [
    (name, chapter)
    for name, chapter in (
        ("sorter", "school"),
        ("weight", "gym"),
        ("trace", "bank"),
        ("path", "post"),
        ("stack", "observatory"),
        ("slice", "market"),
        ("scope", "observatory"),
        ("errors", "gym"),
        ("errors", "warehouse"),
        ("flow", "library"),
        ("lines", "workshop"),
        ("memory", "gym"),
        ("labels", "school"),
        ("lamp", "workshop"),
        ("dial", "bank"),
        ("disguise", "spytower"),
        ("family", "cafe"),
        ("shelf", "archive"),
        ("pipe", "factory"),
        ("tokens", "press"),
        ("tree", "clocktower"),
        ("paint", "lighthouse"),
        ("wrap", "guild"),
        ("repair", "toyshop"),
        ("sorting", "racetrack"),
        ("signal", "station"),
        ("git", "townhall"),
        ("detective", "warehouse"),
        ("relay", "telegraph"),
        ("window", "glassworks"),
        ("routes", "radio"),
        ("tidy", "old_house"),
        ("drill", "market"),
        ("boss", "market"),
    )
]


def open_game(app, name, chapter_id):
    app.save.options["free_play"] = True
    chapter = app.course.by_id[chapter_id]
    game = {"drill": DrillState, "boss": BossState}.get(name) or GAMES[name]
    state = game(app, chapter)
    app.push(state)
    app.frame([], 0.016)
    press(app, pygame.K_RETURN)
    return state


@pytest.mark.parametrize(("name", "chapter"), CASES)
def test_a_perfect_player_wins(app, language, name, chapter):
    app.texts.language = language
    state = open_game(app, name, chapter)
    for _ in range(80):
        if state.phase != "play":
            break
        solve(app, state)
        app.frame([], 0.016)
        if state.feedback:
            assert state.feedback[0], (getattr(state.round, "task", None), state.feedback)
            press(app, pygame.K_RETURN)
    assert state.phase == "result" and state.result
    assert app.save["xp"] > 0
    app.frame([], 0.016)
    press(app, pygame.K_RETURN)
    assert state not in app.states


def test_no_block_of_a_flowchart_starts_in_its_right_place(course):
    for chapter in course.chapters:
        for spec in chapter.games.get("flow", []):
            for seed in range(300):
                game = rules.Flow(spec, seed)
                assert len(game.wrong()) == len(game.slots)


@pytest.mark.parametrize(("name", "chapter"), CASES)
def test_random_keys_do_not_win(app, name, chapter):
    dice, wins = random.Random(5), 0
    random.seed(5)  # the games shuffle with this one: every run of the test plays the same games
    keys = [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN, pygame.K_SPACE, pygame.K_RETURN]
    app.draw = lambda: None  # only the rules matter here, so do not paint
    for _ in range(3 if name == "lines" else 15):
        state = open_game(app, name, chapter)
        for _ in range(4000):
            if state.phase != "play":
                break
            if getattr(state, "process", None):
                wait_for(app, lambda state=state: not state.process)
                continue
            events = [key(dice.choice(keys))]
            if name in ("drill", "boss", "trace", "path", "stack", "dial", "shelf", "git", "detective"):
                events.insert(0, pygame.event.Event(pygame.TEXTINPUT, text=dice.choice("0123456789")))
            app.frame(events, 0.05)
        wins += state.phase == "result" and bool(state.result)
        app.pop()
    assert wins == 0


@pytest.mark.parametrize(
    ("name", "chapter_id"),
    [("machine", "workshop"), ("machine", "bank"), ("maze", "maze"), ("trap", "observatory")],
)
def test_the_code_games_accept_the_solution(app, name, chapter_id):
    state = open_game(app, name, chapter_id)
    press(app, pygame.K_F5)  # the starter code is not enough
    wait_for(app, lambda: state.messages is None)
    assert not state.feedback and state.note
    for level in state.levels:
        state.editor.set_text(level["solution"])
        state.PACE = state.STEP = 0.01
        press(app, pygame.K_F5)
        wait_for(app, lambda: state.feedback)
        press(app, pygame.K_RETURN)
    assert state.phase == "result" and state.result


def test_the_machine_survives_broken_and_endless_code(app):
    state = open_game(app, "machine", "workshop")
    for code in ("if weight >", "while True:\n    pass", "raise SystemExit", "import os\nos._exit(3)"):
        state.editor.set_text(code)
        press(app, pygame.K_F5)
        wait_for(app, lambda: state.messages is None)
        assert not state.feedback


def test_pausing_and_leaving(app):
    state = open_game(app, "drill", "market")
    press(app, pygame.K_ESCAPE, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN)
    assert state not in app.states


def test_a_typed_answer_may_look_different():
    question = {"kind": "value", "answer": "'ab'"}
    assert rules.question_right(question, ' "ab" ') and not rules.question_right(question, "ab")
    assert rules.question_right({"kind": "value", "answer": repr("a\nb")}, repr("a\nb"))
    assert rules.question_right({"kind": "prints", "answer": "a\nb"}, r"a\nb")
    assert rules.question_right({"kind": "error", "answer": "KeyError"}, "keyerror")
    assert not rules.question_right({"kind": "value", "answer": "4"}, "4.0")


def test_the_weight_rack_explains_itself(app, language):
    app.texts.language = language
    state = open_game(app, "weight", "gym")
    lives = state.round.lives
    press(app, pygame.K_RETURN)  # an empty bar: a hint, but no heart is lost
    assert state.empty and not state.feedback and state.round.lives == lives
    press(app, pygame.K_UP)
    assert not state.empty and state.load == [1]
    state.round.tasks[state.round.index] = "2 + 3 * 4"
    press(app, pygame.K_RETURN)
    assert state.round.lives == lives - 1
    assert "`1`" in state.feedback[1] and "`10 + 2 + 2 = 14`" in state.feedback[1]
    assert state.feedback_rect().top > 100


def test_every_weight_can_be_loaded(app):
    for chapter in app.course.chapters:
        for spec in chapter.games.get("weight", []):
            for expression in spec["expressions"]:
                value = rules.evaluate(ast.parse(expression, mode="eval"))
                plates = rules.plates_for(value)
                assert sum(plates) == value and 0 < len(plates) <= 14, expression


def test_every_crash_is_explained(app, language):
    """The report on the right, the friendly explanation and the options fit for every program."""
    from pyquest.games.judge import crash
    from pyquest.ui.rich import measure

    app.texts.language = language
    for chapter in app.course.chapters:
        app.push(state := GAMES["errors"](app, chapter))
        press(app, pygame.K_RETURN)
        state.round = rules.Errors(chapter.games["errors"], 1, crash)
        for place, task in enumerate(state.round.tasks):
            state.round.index = place
            app.frame([], 0.016)
            assert app.texts.explain_error(f"{task['kind']}:"), task["kind"]
            assert measure(app, state.report(task), state.REPORT.w - 14, 7.5) <= state.REPORT.h - 10
            assert state.code_place(task)[0] >= 5.5, task["spec"]["code"]
            assert len(set(task["options"])) == len(task["options"])
        app.pop()
