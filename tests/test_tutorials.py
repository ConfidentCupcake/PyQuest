"""The tutorials: whoever follows the coach gets to the end, and other keys do no harm."""

import random
import re
import time

import pygame
import pytest
from helpers import key, press, type_text, wait_for

from pyquest.states.coach import KEYS, SIZE, TEXT, TUTORIALS
from pyquest.states.drill import BossState, DrillState
from pyquest.states.games import GAMES
from pyquest.states.project import ProjectState
from pyquest.ui.rich import measure

PLACES = {"trace": "bank", "path": "post", "slice": "market", "flow": "library", "lines": "workshop"}
PLACES |= {"machine": "workshop", "trap": "observatory", "scope": "observatory", "stack": "observatory"}
PLACES |= {"labels": "school", "lamp": "workshop", "dial": "bank", "disguise": "spytower"}
PLACES |= {"family": "cafe", "shelf": "archive", "pipe": "factory", "tokens": "press"}
PLACES |= {"tree": "clocktower", "paint": "lighthouse", "wrap": "guild", "repair": "toyshop"}
PLACES |= {"sorting": "racetrack", "signal": "station", "git": "townhall"}
PLACES |= {"maze": "maze", "window": "glassworks", "routes": "radio", "tidy": "old_house"}
PLACES |= {"detective": "warehouse", "relay": "telegraph", "lab": "shipyard"}
NAMES = [name for name in TUTORIALS if name != "project"]


def ready(app, name):
    """The start page of a game that this player has never seen."""
    app.save["tutorials"] = []
    chapter = app.course.by_id[PLACES.get(name, "gym")]
    state = DrillState(app, chapter) if name == "drill" else GAMES[name](app, chapter)
    app.push(state)
    app.frame([], 0.016)
    return state


def obey(app, coach) -> None:
    """Do what the current step asks for."""
    step, number = coach.step, coach.number
    names = step.get("keys", ["enter"])
    if names[0] == "text" and "process" in step["until"]:
        for _ in range(200):  # the program that is running may ask several questions
            if coach.number > number or coach.over:
                break
            press(app, pygame.K_RETURN)
            time.sleep(0.03)
    elif names[0] == "text":
        wanted = re.findall(r"`([^`]+)`", step["en"])[-1]
        target = re.search(r"== (?P<quote>['\"])(?P<text>.*)(?P=quote)$", step["until"])
        entry = getattr(coach.state, "entry", None)
        if entry and target:
            wanted = target["text"].replace("\\n", "\n")[len(entry.text) :]
        for letter in wanted:
            if coach.number == number:
                type_text(app, letter)
    elif names[0] == "none":
        wait_for(app, lambda: coach.number > number or coach.over)
    else:
        shift = pygame.KMOD_SHIFT if names[0].startswith("shift+") else 0
        press(app, KEYS[names[0].removeprefix("shift+")][0], mod=shift)
    app.frame([], 0.016)


def follow(app, state) -> int:
    turns = 0
    while state.coach:
        coach, number = state.coach, state.coach.number
        obey(app, coach)
        turns += 1
        if state.coach and coach.number == number and busy(state):
            wait_for(app, lambda c=coach, n=number: not state.coach or c.number > n or not busy(state))
        assert turns < 60, (coach.name, coach.number)
    return turns


def busy(state) -> bool:
    return bool(getattr(state, "process", None) or getattr(state, "messages", None))


@pytest.mark.parametrize("name", NAMES)
def test_following_the_coach_leads_to_the_end(app, language, name):
    app.texts.language = language
    state = ready(app, name)
    chapter, xp = state.chapter, app.save["xp"]
    press(app, pygame.K_RETURN)
    assert state.coach
    follow(app, state)
    assert state.phase == "ready" and state.chapter is chapter
    assert name in app.save["tutorials"]
    assert app.save["xp"] == xp and not app.save["scores"] and not app.save["memory"]  # nothing counted
    press(app, pygame.K_RETURN)
    assert state.phase == "play" and not state.coach  # the second start is a real round


@pytest.mark.parametrize("name", NAMES)
def test_other_keys_do_no_harm(app, name):
    state = ready(app, name)
    press(app, pygame.K_RETURN)
    dice = random.Random(3)
    keys = [k for group in KEYS.values() for k in group if k not in KEYS["f5"]] + [pygame.K_x, pygame.K_TAB]
    for _ in range(400):
        if not state.coach:
            break
        app.frame([key(dice.choice(keys), dice.choice((0, 0, pygame.KMOD_SHIFT)))], 0.05)
    lives = getattr(state.round, "lives", 3)
    assert lives == getattr(state.round, "LIVES", 3)  # no wrong answer was possible
    if state.coach:
        press(app, pygame.K_ESCAPE)
    assert state.phase == "ready"


def test_the_tutorial_can_be_skipped_and_repeated(app):
    state = ready(app, "weight")
    press(app, pygame.K_TAB)
    assert state.phase == "play" and not state.coach and "weight" in app.save["tutorials"]
    app.pop()
    app.push(state := GAMES["weight"](app, app.course.by_id["gym"]))
    press(app, pygame.K_F1)
    assert state.coach
    press(app, pygame.K_ESCAPE)
    assert state in app.states and state.phase == "ready"


def test_the_boss_needs_no_tutorial_of_its_own(app):
    ready(app, "drill")
    press(app, pygame.K_TAB)
    app.push(boss := BossState(app, app.course.by_id["gym"]))
    press(app, pygame.K_RETURN)
    assert boss.phase == "play" and not boss.coach


@pytest.mark.parametrize("chapter", ["school", "gym"])
def test_the_first_project_explains_the_editor(app, chapter):
    app.save["tutorials"] = []
    project = app.course.by_id[chapter].projects[0]
    app.push(state := ProjectState(app, project, app.course.by_id[chapter]))
    follow(app, state)
    assert "project" in app.save["tutorials"] and state.check.done and not state.check.passed
    app.push(second := ProjectState(app, app.course.by_id["bank"].projects[0], app.course.by_id["bank"]))
    assert not second.coach
    press(app, pygame.K_F1, mod=pygame.KMOD_SHIFT)
    assert second.coach
    press(app, pygame.K_ESCAPE)
    assert not second.coach and second in app.states


def test_all_steps_fit_into_the_box(app, language):
    app.texts.language = language
    state = ready(app, "weight")
    for name, spec in TUTORIALS.items():
        for number, step in enumerate(spec["steps"], 1):
            assert measure(app, state.pick(step), TEXT.w, SIZE) <= SIZE * 1.35 * 2 + 0.1, (name, number)
            assert set(step.get("keys", [])) <= {*KEYS, "text", "shift+enter", "shift+down"}
            assert ("keys" in step) == ("until" in step), (name, number)
