"""Plays every chapter as a person would, with key presses only and with closed doors (no free play).

Run it with: python -m pytest -m slow
"""

import pygame
import pytest
from helpers import press, solve, wait_for

from pyquest.content import Course
from pyquest.runner.python import find_python, has_package
from pyquest.states.building import BuildingState
from pyquest.states.finale import FinaleState
from pyquest.states.lesson import LessonState
from pyquest.states.map import MapState
from pyquest.states.parts import TurnPart
from pyquest.ui.editor import Editor

pytestmark = pytest.mark.slow
CHAPTERS = [chapter.id for chapter in Course().chapters]
DAY = "2026-01-01"


def finish_everything_before(app, chapter) -> None:
    for earlier in app.course.chapters:
        if earlier.order < chapter.order:
            app.save["bosses"][earlier.id] = DAY
            app.save["lessons"].update({f"{earlier.id}/{lesson.id}": DAY for lesson in earlier.lessons})
            app.save["projects"].update({project.id: DAY for project in earlier.projects})


def play_lesson(app, state) -> None:
    for _ in range(200):
        if state not in app.states:
            return
        example, part = state.waiting, state.part
        if isinstance(part, TurnPart):  # solve the exercise
            part.editor = Editor(state.lesson.deeper.turn.solution)
            wait_for(app, lambda part=part: part.wanted and not part.asking)
            press(app, pygame.K_F5)
            wait_for(app, lambda part=part: not part.messages)
            assert part.solved, (state.lesson.id, part.note, part.events)
        press(app, pygame.K_RETURN)
        if example:
            wait_for(app, lambda example=example: example.done)
            assert example.code.mode == "error" or "Traceback" not in example.output, example.output
    raise AssertionError("the lesson never ends")


def play_game(app, state) -> None:
    press(app, pygame.K_RETURN)
    if state.name in ("machine", "trap", "lab", "maze"):
        for level in state.levels:
            state.editor.set_text(level["solution"])
            state.PACE = state.STEP = 0.01
            press(app, pygame.K_F5)
            wait_for(app, lambda: state.feedback)
            press(app, pygame.K_RETURN)
    for _ in range(60):
        if state.phase != "play":
            break
        solve(app, state)
        app.frame([], 0.016)
        if state.phase == "play" and state.feedback:
            assert state.feedback[0], (state.name, getattr(state.round, "task", None), state.feedback)
            press(app, pygame.K_RETURN)
    if state in app.states:
        assert state.phase == "result" and state.result, state.name
        app.frame([], 0.016)
        press(app, pygame.K_RETURN)


def play_project(app, state) -> None:
    solution = state.project.solution
    for number, name in enumerate(state.names):
        if name in solution:
            state.open_file(number)
            state.editor.set_text(solution[name])
    press(app, pygame.K_F6)
    wait_for(app, lambda: state.check.done, 60)
    app.frame([], 0.016)
    assert state.check.passed, [r for r in state.check.results if not r["ok"]]
    press(app, pygame.K_F4)
    app.frame([], 0.016)
    press(app, pygame.K_ESCAPE, pygame.K_ESCAPE)


@pytest.mark.parametrize("chapter_id", CHAPTERS)
def test_play_the_chapter(app, chapter_id):
    app.texts.language = "de" if CHAPTERS.index(chapter_id) % 2 else "en"
    course, save, chapter = app.course, app.save, app.course.by_id[chapter_id]
    finish_everything_before(app, chapter)
    world = MapState(app, chapter.map)
    app.push(world)
    door = next(p for p in world.map.places if p.name == chapter_id)
    world.x, world.y = door.x, door.y
    press(app, pygame.K_RETURN)
    building = app.states[-1]
    assert isinstance(building, BuildingState)
    assert not building.boss_ready() and not course.finished(chapter, save)

    for number, entry in enumerate(building.entries):
        if entry[0] == "heading":
            continue
        if entry[0] == "project" and not all(has_package(find_python(), n) for n in entry[1].needs):
            assert entry[1].optional
            continue
        for _ in range(100):
            if building.menu.selected == number:
                break
            press(app, pygame.K_DOWN)
        press(app, pygame.K_RETURN)
        state = app.states[-1]
        assert state is not building, entry
        if entry[0] in ("project", "bug"):
            play_project(app, state)
        elif isinstance(state, LessonState):
            play_lesson(app, state)
        else:
            play_game(app, state)
        if isinstance(app.states[-1], FinaleState):
            for _ in range(100):
                app.frame([], 0.05)
            press(app, pygame.K_RETURN)
            assert chapter_id == "lighthouse"
        assert app.states[-1] is building, entry
        assert building.done(entry), entry

    assert course.finished(chapter, save)
    assert bool(save["finale"]) == (chapter_id == "lighthouse")
    on_map = course.on_map(chapter.map)
    for later in on_map[on_map.index(chapter) + 1 :][:1]:
        assert course.is_open(later, save)
    press(app, pygame.K_ESCAPE)
    app.frame([], 0.016)
    assert app.states[-1] is world
