"""The glossary: search, the words of a page, and the way to the lesson."""

import pygame
import pytest
from helpers import press, solve, type_text

from pyquest.states.building import BuildingState
from pyquest.states.drill import DrillState
from pyquest.states.game import PauseState
from pyquest.states.glossary import PAGE, GlossaryState
from pyquest.states.lesson import LessonState
from pyquest.states.typing import TypingState


def search(app, text) -> list[str]:
    return [word["term"] for word in app.glossary.search(text)]


@pytest.mark.parametrize(
    "query, term",
    [
        ("print", "print()"),
        ("print()", "print()"),
        ("%", "%"),
        ("/", "/"),
        ("//", "//"),
        ("rest", "%"),
        ("modulo", "%"),
        ("wörterbuch", "dict"),
        ("Schleife", "for"),
        ("or", "and / or / not"),
        ("yield", "generator"),
        ("indexerr", "IndexError"),
    ],
)
def test_the_search_finds_the_right_word_first(app, query, term):
    assert search(app, query)[0] == term


def test_the_search_can_find_nothing(app):
    app.push(state := GlossaryState(app))
    type_text(app, "qqqq")
    press(app, pygame.K_DOWN, pygame.K_RETURN)
    assert state.word is None and app.states[-1] is state


def test_every_word_fits_on_its_page(app, language):
    app.texts.language = language
    app.push(state := GlossaryState(app))
    for number, word in enumerate(state.words):
        state.selected = number
        app.frame([], 0.016)
        y, size, height = state.code_place()
        assert size >= 5, word["term"]
        assert y + height < PAGE.bottom - 40, word["term"]
        assert len(word["term"]) * state.char_width(8) < 130, word["term"]


def test_f8_shows_the_words_of_the_page_first(app):
    chapter = app.course.by_id["gym"]
    lesson = next(one for one in chapter.lessons if one.id == "division")
    app.push(state := LessonState(app, chapter, lesson))
    app.frame([], 0.016)
    press(app, pygame.K_F8)
    glossary = app.states[-1]
    assert isinstance(glossary, GlossaryState)
    assert [word["term"] for word in glossary.words[:3]] == ["/", "//", "%"]
    assert len(glossary.words) == len(app.glossary.words)
    press(app, pygame.K_RETURN)  # its lesson is the one below
    assert app.states[-1] is state
    press(app, pygame.K_F8, pygame.K_F8)
    assert app.states[-1] is state


def test_enter_opens_the_lesson_only_if_the_building_is_open(app):
    app.push(BuildingState(app, app.course.chapters[0]))
    press(app, pygame.K_F8)
    type_text(app, "yield")
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], GlossaryState)
    app.save.options["free_play"] = True
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], LessonState) and app.states[-1].lesson.id == "generators"


def test_no_glossary_while_a_question_is_open(app):
    app.push(state := DrillState(app, app.course.chapters[0]))
    press(app, pygame.K_F8)
    assert isinstance(app.states[-1], GlossaryState)
    press(app, pygame.K_F8, pygame.K_RETURN, pygame.K_F8)
    assert app.states[-1] is state and state.phase == "play"
    press(app, pygame.K_ESCAPE, pygame.K_F8)
    assert isinstance(app.states[-1], PauseState)
    press(app, pygame.K_ESCAPE)
    solve(app, state)
    press(app, pygame.K_F8)
    assert isinstance(app.states[-1], GlossaryState)
    app.pop()
    app.push(typing := TypingState(app))
    press(app, pygame.K_F8)
    assert app.states[-1] is typing


def test_a_click_on_an_underlined_word_opens_it(app):
    chapter = app.course.by_id["school"]
    lesson = next(one for one in chapter.lessons if one.id == "variables")
    app.push(state := LessonState(app, chapter, lesson))
    press(app, pygame.K_RETURN)  # past the page that says what it is good for
    app.frame([], 0.016)
    assert state.links
    box, word = state.links[-1]
    app.frame([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=box.center, button=1)], 0.016)
    assert app.states[-1].word is word
