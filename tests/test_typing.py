"""The typing test: texts, keys, speed, options and records."""

import ast

import pygame
import pytest
from helpers import press, type_text

from pyquest.games.typist import Snippets, Typist, Unit, Words, code_units, snippets, word_list
from pyquest.states.typing import AMOUNTS, CODE_LEFT, SOURCES, TypingState
from pyquest.states.typing_base import CARETS, CODE_SIZES, WORD_SIZES
from pyquest.states.typing_options import TypingOptions
from pyquest.ui.themes import THEMES


class Fixed:
    """A text that a test knows."""

    def __init__(self, *units):
        self.units = units

    def take(self, count):
        return [Unit(unit) if isinstance(unit, str) else unit for unit in self.units]


def write(typist, text: str) -> None:
    for char in text:
        typist.type(char)


# --- texts --------------------------------------------------------------------------
@pytest.mark.parametrize("language", ["en", "de"])
def test_the_word_lists_are_clean(language):
    words = word_list(language)
    assert len(words) == len(set(words)) > 400
    assert all(word.isalpha() for word in words)


def test_german_words_are_typed_with_their_own_letters():
    assert {"für", "Straße", "Mädchen", "schön"} <= set(word_list("de"))


def test_every_snippet_is_python_and_fits(app):
    app.push(state := TypingState(app))
    for code in snippets():
        ast.parse(code)
        assert "  " not in "\n".join(line.strip() for line in code.split("\n")), code
        assert code.isascii()
        width = max(map(len, code.split("\n"))) + 1
        assert CODE_LEFT + width * state.char_width(max(CODE_SIZES.values())) < 475, code


def test_units_give_the_code_back():
    for code in snippets():
        units = code_units(code)
        assert "".join(unit.lead + unit.text + unit.end for unit in units) == code


def test_punctuation_and_numbers_only_on_request():
    plain = " ".join(unit.text for unit in Words("en", 1).take(400))
    assert plain.replace(" ", "").isalpha()
    marks = " ".join(unit.text for unit in Words("en", 1, punctuation=True).take(400))
    assert "." in marks and "," in marks and not any(char.isdigit() for char in marks)
    assert any(unit.text.isdigit() for unit in Words("en", 1, numbers=True).take(400))


# --- keys and speed --------------------------------------------------------------------
def test_a_perfect_text():
    typist = Typist(Fixed("hello", "world"), words=2)
    write(typist, "hello worl")
    typist.update(12)
    assert not typist.over
    write(typist, "d")  # the last right letter ends the test
    assert typist.over and typist.accuracy == 100
    assert typist.wpm == pytest.approx(11 / 5 / (12 / 60))
    assert typist.letters() == (10, 0, 0, 0)


def test_the_clock_starts_with_the_first_key():
    typist = Typist(Words("en", 3), seconds=15)
    typist.update(5)
    assert typist.time == 0
    typist.type(typist.unit.text[0])
    typist.update(20)
    assert typist.over and typist.time == 15 and len(typist.samples) == 15


def test_mistakes_extra_and_missing_letters():
    typist = Typist(Fixed("cat", "house", "end"), words=3)
    write(typist, "cxtss hou en")
    typist.update(6)
    write(typist, "d")
    assert typist.over
    assert typist.letters() == (8, 1, 2, 2)
    assert typist.wpm == pytest.approx(3 / 5 / (6 / 60))  # only "end" counts
    assert typist.accuracy < 100


def test_backspace_opens_only_wrong_words_again():
    typist = Typist(Fixed("one", "two", "six"), words=3)
    write(typist, "one ")
    typist.backspace()
    assert typist.index == 1
    write(typist, "twx ")
    typist.backspace()
    assert typist.typed == ["one", "twx"]
    typist.backspace(word=True)
    assert typist.typed == ["one", ""]


def test_code_needs_enter_at_the_end_of_a_line():
    typist = Typist(Fixed(*code_units("if x:\n    go()")), words=1)
    write(typist, "if x:")
    assert not typist.type(" ") and typist.index == 1
    assert typist.type("\n") and typist.index == 2  # the indentation comes by itself
    write(typist, "go()")
    assert typist.over


@pytest.mark.parametrize("source", [Words("de", 2), Snippets(2)])
def test_the_text_never_runs_out(source):
    typist = Typist(source, seconds=120)
    for _ in range(700):
        write(typist, typist.unit.text + typist.unit.end)
    assert typist.accuracy == 100 and len(typist.units) > typist.index + 40


# --- the screen ----------------------------------------------------------------------------
def play(app, state) -> None:
    """Type the whole text without a mistake, with real key events."""
    while not state.finished:
        unit = state.typist.unit
        type_text(app, unit.text)
        if state.finished:
            break
        if unit.end == "\n":
            press(app, pygame.K_RETURN)
        else:
            type_text(app, " ")
        for _ in range(10):
            app.frame([], 0.05)


@pytest.mark.parametrize("source", SOURCES)
@pytest.mark.parametrize("kind", AMOUNTS)
def test_every_kind_of_test_can_be_finished(app, source, kind):
    app.save["typing"].update(source=source, kind=kind, amounts={"time": 15, "words": 10})
    app.push(state := TypingState(app))
    app.frame([], 0.016)
    play(app, state)
    assert state.record and app.save.best(state.key) > 0
    assert app.save["xp"] == 30
    app.frame([], 0.016)
    press(app, pygame.K_TAB)
    assert not state.finished and not state.typist.started
    play(app, state)
    assert app.save["xp"] == 30  # the points are given only once


def test_the_cursor_stays_on_the_screen_in_long_code(app):
    app.save["typing"].update(source="python", kind="time", amounts={"time": 120, "words": 10})
    app.push(state := TypingState(app))
    for _ in range(90):
        unit = state.typist.unit
        type_text(app, unit.text)
        press(app, pygame.K_RETURN) if unit.end == "\n" else type_text(app, " ")
    for _ in range(60):
        app.frame([], 0.016)
    row = state.layout()[1][0]
    assert row > 15 and 0 <= row - state.scroll <= 3
    app.screen.fill((0, 0, 0))
    app.draw()
    area = app.view.rect_to_screen((0, 80, 480, 120))
    colors = {
        tuple(app.screen.get_at((x, y)))[:3]
        for x in range(area.x, area.right, 2)
        for y in range(area.y, area.bottom, 2)
    }
    assert state.theme.bright in colors


def test_the_options_work_with_keys_and_mouse(app):
    app.push(state := TypingState(app))
    app.frame([], 0.016)
    assert app.save["typing"]["source"] == "en"
    press(app, pygame.K_RIGHT, pygame.K_RIGHT, pygame.K_RETURN)
    assert app.save["typing"]["source"] == "de"
    rect = next(item[3] for item in state.items() if item[:2] == ("kind", "words"))
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=app.view.to_screen(rect.center), button=1)
    app.frame([click], 0.016)
    assert app.save["typing"]["kind"] == "words" and state.typist.words == 25
    type_text(app, "x")  # the first letter starts the test, and the options are gone
    app.frame([click], 0.016)
    assert state.typist.started
    press(app, pygame.K_ESCAPE)
    assert app.states == [state] and not state.typist.started
    press(app, pygame.K_ESCAPE)
    assert not app.states


def test_random_keys_are_no_record(app):
    app.save["typing"]["kind"] = "words"
    app.push(state := TypingState(app))
    for _ in range(25):
        type_text(app, "qqq ")
    assert state.finished and not state.record and not app.save["scores"]
    assert app.save["xp"] == 0


def test_the_options_fit_in_both_languages(app, language):
    app.texts.language = language
    app.push(state := TypingState(app))
    for size in ((480, 270), (960, 540), (1920, 1080)):
        app.screen = pygame.display.set_mode(size)
        app.frame([], 0.016)
        rects = [item[3] for item in state.items() if item[0] != "open"]
        assert rects[0].left > 4 and rects[-1].right < 476
        assert all(a.right <= b.left + 1 for a, b in zip(rects, rects[1:], strict=False))


# --- themes and settings ---------------------------------------------------------------------
def contrast(first, second) -> float:
    """How well two colours can be told apart: 1 is not at all, 21 is black on white."""

    def light(color):
        parts = [c / 255 for c in color]
        parts = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]

    dark, bright = sorted((light(first), light(second)))
    return (bright + 0.05) / (dark + 0.05)


@pytest.mark.parametrize("name", THEMES)
def test_every_theme_can_be_read(name):
    theme = THEMES[name]
    assert contrast(theme.bright, theme.back) > 7
    assert contrast(theme.soft, theme.back) > 4 and contrast(theme.soft, theme.pill) > 3.4
    assert contrast(theme.wrong, theme.back) > 3.5
    assert contrast(theme.quiet, theme.back) > 3
    assert contrast(theme.caret or theme.back, theme.bright) > 3.5
    assert contrast(theme.bright, theme.soft) > 1.7  # typed and not typed


@pytest.mark.parametrize("caret", CARETS)
@pytest.mark.parametrize("size", WORD_SIZES)
def test_every_look_can_be_drawn(app, caret, size):
    app.push(state := TypingState(app))
    for name in THEMES:
        app.save["typing"].update(theme=name, caret=caret, size=size)
        for source in ("en", "python"):
            state.set("source", source)
            type_text(app, state.typist.unit.text[:1] + "x")
            assert tuple(app.screen.get_at((3, 3)))[:3] == state.theme.back


def test_the_settings_are_used_and_kept(app):
    app.push(state := TypingState(app))
    press(app, pygame.K_F2)
    menu = app.states[-1]
    assert isinstance(menu, TypingOptions)
    press(app, pygame.K_RIGHT)
    assert app.save["typing"]["theme"] == list(THEMES)[1]
    rect = dict(menu.chips())["paper"]
    where = app.view.to_screen(rect.center)
    app.frame([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=where, button=1)], 0.016)
    assert state.theme is THEMES["paper"]
    press(app, pygame.K_UP, pygame.K_UP, pygame.K_RETURN, pygame.K_ESCAPE)  # wrong letters
    assert app.states[-1] is state and state.typist.strict


def test_an_unknown_look_does_no_harm(app):
    app.save["typing"].update(theme="gone", caret="gone", size="gone")
    app.push(TypingState(app))
    press(app, pygame.K_F2, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_RIGHT)
    assert app.save["typing"]["theme"] in THEMES and app.save["typing"]["caret"] in CARETS


def test_wrong_letters_can_be_refused():
    typist = Typist(Fixed("cat", "dog"), words=2, strict=True)
    write(typist, "cx at")
    assert typist.typed == ["cat"] and typist.accuracy == 60
    write(typist, " dog")
    assert typist.over and typist.letters() == (6, 0, 0, 0)


def test_the_buttons_and_hints_fit(app, language):
    app.texts.language = language
    app.push(state := TypingState(app))
    for finished in (False, True):
        state.finished = finished
        rects = [item[3] for item in state.items() if item[0] == "open"]
        assert len(rects) == 2 and rects[-1].right < 390
    keys = [("tab", "typing_new"), ("← → enter", "typing_options"), *state.KEYS]
    char = state.char_width(7)
    assert sum((len(k) + len(state.t(v)) + 3) * char + 6 for k, v in keys) + 14 * 4 < 470


# --- the ghost ------------------------------------------------------------------------
@pytest.mark.parametrize("source", ["en", "python"])
def test_the_ghost_types_your_best_round_again(app, source):
    app.save["typing"].update(source=source, kind="words", ghost="own")
    app.save["typing"]["amounts"]["words"] = 10
    app.push(state := TypingState(app))
    assert state.ghost is None  # nobody has played yet
    for _ in range(400):
        if state.finished:
            break
        unit = state.typist.unit
        type_text(app, unit.text)
        app.frame([], 0.2)
        if not state.finished:
            type_text(app, " ") if unit.end == " " else press(app, pygame.K_RETURN)
    ghost = app.save["ghosts"][state.key]
    assert ghost["speed"] == app.save.best(state.key) and ghost["keys"][0][0] == 0
    words = [unit.text for unit in state.typist.units]
    state.restart()
    assert [unit.text for unit in state.typist.units] == words  # the same text again
    type_text(app, words[0][0])
    for _ in range(10):
        app.frame([], 0.1)
    assert state.lead() < 0 and state.ghost_place()[0] >= 3
    app.frame([], 0.0)  # draws both cursors
    slow = state.typist
    slow.time = 100.0
    state.finish()
    assert app.save["ghosts"][state.key] == ghost  # a slower round changes nothing


def test_the_ghost_can_be_somebody_else(app, monkeypatch):
    app.save["typing"].update(source="en", kind="words", ghost="best")
    other = {"ghosts": {}, "scores": {}}
    monkeypatch.setattr(app, "everyone", lambda: [("Mia", False, other), ("Test", True, app.save.data)])
    app.push(state := TypingState(app))
    app.save["ghosts"][state.key] = {"seed": 1, "speed": 20, "keys": [[0, 0, 1]]}
    other["ghosts"][state.key] = {"seed": 2, "speed": 30, "keys": [[0, 0, 1]]}
    state.restart()
    assert state.seed == 2 and state.ghost["name"] == "Mia"
    app.save["typing"]["ghost"] = "off"
    state.restart()
    assert state.ghost is None
