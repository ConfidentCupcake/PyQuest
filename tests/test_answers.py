"""Typed answers: several lines, the box for the correct answer, and readable headings."""

import pygame
import pytest
from helpers import key, press, type_text, wait_for

from pyquest import settings
from pyquest.art import TALL
from pyquest.states.drill import BossState, DrillState
from pyquest.states.lesson import Example, LessonState
from pyquest.states.map import MapState
from pyquest.states.games import GAMES
from pyquest.ui import clipboard
from pyquest.ui.entry import Entry

SHIFT = pygame.KMOD_LSHIFT


def test_shift_enter_starts_a_new_line_and_enter_does_not():
    entry = Entry(multiline=True)
    entry.insert("3.5")
    assert entry.handle(key(pygame.K_RETURN, SHIFT))
    entry.insert("3")
    assert entry.text == "3.5\n3" and entry.rows == 2
    assert not entry.handle(key(pygame.K_RETURN))


def test_the_arrow_keys_move_between_the_lines():
    entry = Entry("abc\nd\nefg", multiline=True)
    entry.handle(key(pygame.K_UP))
    assert entry.place == (1, 1)
    entry.handle(key(pygame.K_UP))
    assert entry.place == (0, 1)
    entry.handle(key(pygame.K_END))
    entry.handle(key(pygame.K_DOWN))
    entry.handle(key(pygame.K_BACKSPACE))
    assert entry.text == "abc\n\nefg"


def test_pasted_lines_stay_lines_only_where_lines_are_allowed(monkeypatch):
    monkeypatch.setattr(clipboard, "paste", lambda: "1\r\n2")
    for multiline, wanted in ((True, "1\n2"), (False, "1 2")):
        entry = Entry(multiline=multiline)
        entry.handle(key(pygame.K_v, pygame.KMOD_CTRL))
        assert entry.text == wanted


@pytest.mark.parametrize("game", [DrillState, BossState])
@pytest.mark.parametrize("separator", ["lines", "spaces"])
def test_an_answer_with_two_lines_can_be_typed(app, game, separator):
    question = next(
        q
        for c in app.course.chapters
        for q in c.drills
        if q["kind"] == "prints" and q["answer"].count("\n") == 1
    )
    chapter = next(c for c in app.course.chapters if question in c.drills)
    state = game(app, chapter)
    app.push(state)
    press(app, pygame.K_RETURN)
    state.round.tasks[state.round.index] = question
    first, second = question["answer"].split("\n")
    type_text(app, first)
    if separator == "lines":
        press(app, pygame.K_RETURN, mod=SHIFT)
    else:
        type_text(app, " ")
    assert not state.feedback
    type_text(app, second)
    press(app, pygame.K_RETURN)
    assert state.feedback[0]


def test_a_guess_in_a_lesson_may_have_several_lines(app):
    for chapter in app.course.chapters:
        for lesson in chapter.lessons:
            state = LessonState(app, chapter, lesson)
            for number, page in enumerate(state.pages):
                example = next((b for b in page if isinstance(b, Example)), None)
                if example and example.asks and "\nprint" in example.code.text:
                    app.push(state)
                    state.page = number
                    type_text(app, "1")
                    press(app, pygame.K_RETURN, mod=SHIFT)
                    assert example.process is None
                    press(app, pygame.K_BACKSPACE, pygame.K_BACKSPACE, pygame.K_BACKSPACE, pygame.K_LEFT)
                    assert state.page == number  # an empty guess does not turn the page
                    type_text(app, "1")
                    press(app, pygame.K_RETURN, mod=SHIFT)
                    type_text(app, "2")
                    press(app, pygame.K_RETURN)
                    wait_for(app, lambda example=example: example.done)
                    assert example.guess == "1\n2"
                    return
    raise AssertionError("no lesson asks for two lines")


def test_nothing_shines_through_the_answer_box(app):
    """The names of the bins are on the same layer as the feedback and must be covered by it."""
    app.save.options["free_play"] = True
    state = GAMES["sorter"](app, app.course.by_id["school"])
    app.push(state)
    press(app, pygame.K_RETURN)
    state.feedback = (False, "")
    app.frame([], 0.016)
    app.draw()
    rect = app.view.rect_to_screen(state.feedback_rect().inflate(-8, -8))
    rect.height = rect.height * 3 // 4  # below that is the line "Enter: go on"
    rect.top += rect.height // 2
    rect.height //= 2
    colors = {
        tuple(app.screen.get_at((x, y)))[:3]
        for x in range(rect.x, rect.right)
        for y in range(rect.y, rect.bottom)
    }
    assert colors == {tuple(settings.PANEL)[:3]}


@pytest.mark.parametrize("name", ["town", "harbour", "island"])
def test_tall_things_on_the_maps_are_complete(app, name):
    tiles = MapState(app, name).map
    lower = {
        (sheet, low): (sheet, high) for (sheet, high), low in TALL.items() if (sheet, low) != ("factory", 85)
    }
    names = [tiles.tile(gid) if gid else None for gid in tiles.things]
    for i, tile in enumerate(names):
        if tile in TALL and tile != ("factory", 73):
            assert i + tiles.width < len(names) and names[i + tiles.width] == (tile[0], TALL[tile]), (tile, i)
        if tile in lower:
            assert i >= tiles.width and names[i - tiles.width] == lower[tile], (tile, i)
