"""Several players on one computer, and their high scores."""

import json

import pygame
import pytest
from helpers import press, solve, type_text, wait_for

from pyquest import scores
from pyquest.app import App
from pyquest.players import Players
from pyquest.save import ROUNDS, Save
from pyquest.states.arcade import ArcadeDrill, ArcadeState
from pyquest.states.building import BuildingState
from pyquest.states.drill import DrillState, ReviewState
from pyquest.states.lesson import Example, LessonState
from pyquest.states.map import MapState
from pyquest.states.looks import LooksState
from pyquest.states.modes import OfferState
from pyquest.states.players import NameState, PlayersState
from pyquest.states.scores import TABS, ScoresState
from pyquest.states.story import StoryState
from pyquest.states.title import TitleState


@pytest.fixture
def home(tmp_path):
    """A game with real files in a folder of its own."""
    game = App(players=Players(tmp_path))
    game.running = True
    yield game
    while game.states:
        game.states.pop().close()
    pygame.quit()


# --- players -----------------------------------------------------------------------------
def test_the_files_from_before_belong_to_the_first_player(tmp_path):
    old = {"xp": 530, "typing": {"source": "en", "best": {"en/time/30": 39.6}}}
    (tmp_path / "save.json").write_text(json.dumps(old), encoding="utf-8")
    game = App(players=Players(tmp_path))
    assert game.player == "1" and game.save["xp"] == 530
    assert game.project_dir == tmp_path / "projects"
    assert game.save.best("typing/en/time/30") == 39.6
    game.save.write()
    assert Save(tmp_path / "save.json").best("typing/en/time/30") == 39.6
    pygame.quit()


def test_the_name_is_asked_once(home, tmp_path):
    home.push(TitleState(home))
    press(home, pygame.K_RETURN)
    assert isinstance(home.states[-1], NameState)
    press(home, pygame.K_RETURN)
    assert home.states[-1].note  # an empty name is not taken
    type_text(home, "Mia")
    press(home, pygame.K_RETURN)
    assert isinstance(home.states[-1], LooksState)  # then what your character looks like
    press(home, pygame.K_RIGHT, pygame.K_RETURN)
    assert home.save["look"] == home.hero == "Villager3"
    assert isinstance(home.states[-1], OfferState)  # and then what they already know
    press(home, pygame.K_RETURN)
    assert isinstance(home.states[-1], StoryState)  # and the story begins
    press(home, pygame.K_ESCAPE)
    assert isinstance(home.states[-1], MapState) and home.save["name"] == "Mia"
    assert Save(tmp_path / "save.json")["name"] == "Mia"
    press(home, pygame.K_ESCAPE)
    press(home, pygame.K_RETURN)
    assert isinstance(home.states[-1], MapState)


def test_every_player_has_their_own_progress(home, tmp_path):
    home.save["name"], home.save["xp"] = "Mia", 70
    home.save.options["language"] = home.texts.language = "de"
    home.push(PlayersState(home))
    press(home, pygame.K_DOWN, pygame.K_RETURN)
    type_text(home, "mia")
    press(home, pygame.K_RETURN)
    assert home.states[-1].note and home.player == "1"  # the name is taken
    press(home, *[pygame.K_BACKSPACE] * 3)
    type_text(home, "Ben")
    press(home, pygame.K_RETURN)
    assert home.player == "2" and home.save["name"] == "Ben" and home.save["xp"] == 0
    assert home.texts.language == "de"  # the settings of the moment go along
    assert home.project_dir == tmp_path / "players" / "2" / "projects"
    home.save.finish("lessons", "school/print", 20)
    press(home, pygame.K_UP, pygame.K_RETURN)
    assert home.player == "1" and home.save["xp"] == 70
    assert App(players=Players(tmp_path)).player == "1"
    names = [(name, me, data["xp"]) for name, me, data in home.everyone()]
    assert names == [("Mia", True, 70), ("Ben", False, 20)]


def test_a_name_can_be_changed(home):
    home.save["name"] = "Mia"
    home.push(PlayersState(home))
    press(home, pygame.K_F2)
    type_text(home, "!")
    press(home, pygame.K_RETURN)
    assert home.save["name"] == "Mia!" and isinstance(home.states[-1], PlayersState)


def test_damaged_files_of_others_are_left_alone(home, tmp_path):
    player = home.players.add("Ben", home.save.options)
    file = tmp_path / "players" / player / "save.json"
    file.write_text("{oh", encoding="utf-8")
    (tmp_path / "players.json").write_text("[]", encoding="utf-8")
    assert home.players.current == "1"
    assert len(home.everyone()) == 1
    assert file.read_text(encoding="utf-8") == "{oh"


def test_many_players_fit_into_the_list(home):
    for number in range(14):
        home.players.add(f"Player {number}", home.save.options)
    home.push(state := PlayersState(home))
    for _ in range(16):
        press(home, pygame.K_DOWN)
        assert state.menu.selected in state.menu.rects


# --- points --------------------------------------------------------------------------------
def test_points():
    assert scores.points(10, 10, 0, 24, 1, True) == 1000
    assert scores.points(10, 10, 10_000, 24, 1, True) == 800  # slow but right
    assert scores.points(0, 10, 5, 24, 0, False) == 0
    assert scores.points(10, 10, 10_000, 24, 1 / 3, True) > scores.points(7, 10, 0, 24, 0, False)


def test_only_the_best_rounds_are_kept():
    save = Save(None, today=lambda: "2026-12-22")
    assert save.score("a", 500) and not save.score("a", 500) and not save.score("a", 300)
    assert not save.score("b", 0) and "b" not in save["scores"]
    for points in range(20):
        save.score("a", 501 + points)
    assert save.best("a") == 520 and len(save["scores"]["a"]) == ROUNDS


def test_a_round_gives_points(app):
    app.push(game := DrillState(app, app.course.by_id["school"]))
    press(app, pygame.K_RETURN)
    while game.phase == "play":
        solve(app, game)
        press(app, pygame.K_RETURN)
    assert game.record and 950 < app.save.best("school/drill") == game.points <= 1000
    press(app, pygame.K_RIGHT, pygame.K_DOWN, pygame.K_RETURN)
    assert isinstance(app.states[-1], ScoresState) and app.states[-1].board == "chapter/school"
    assert app.states[-1].rows()[0].points == game.points


def test_longer_rounds_in_the_arcade_are_worth_more(app):
    for count in (10, 20):
        app.push(game := ArcadeDrill(app, app.course.chapters[:3], True, count))
        press(app, pygame.K_RETURN)
        while game.phase == "play":
            solve(app, game)
            press(app, pygame.K_RETURN)
        assert game.board == f"arcade/drill/{count}"
        assert count * 95 < app.save.best(game.board) <= count * 100
    assert app.save["scores"]["arcade/drill/10"][0][1] == {"right": 10, "all": 10, "topics": 3}


def test_a_lost_round_counts_a_little_and_the_review_does_not(app):
    app.push(game := DrillState(app, app.course.by_id["school"]))
    press(app, pygame.K_RETURN)
    solve(app, game)
    press(app, pygame.K_RETURN)
    while game.phase == "play":
        type_text(app, "no idea")
        press(app, pygame.K_RETURN, pygame.K_RETURN)
    assert not game.result and 0 < game.points < 100
    assert not ReviewState(app).board


def test_the_guesses_of_a_lesson_give_points_that_can_be_improved(app):
    chapter = app.course.by_id["school"]
    lesson = next(lesson for lesson in chapter.lessons if scores.guesses(lesson))
    board = f"school/lesson/{lesson.id}"
    for good in (False, True):
        app.push(state := LessonState(app, chapter, lesson))
        for page in state.pages:
            for block in page:
                if isinstance(block, Example):
                    block.done = True
                    if block.code.mode == "predict":
                        block.output, block.guess = "42", "42" if good else "7"
        state.page = state.names.index("end")
        press(app, pygame.K_RETURN)
        app.running = True
        assert state not in app.states
        assert app.save.best(board) == (1000 if good else 0)


# --- the boards ----------------------------------------------------------------------------------
def rivals(app) -> None:
    """Two more players, without files."""
    other, third = Save(None), Save(None)
    other["name"], other["xp"] = "Ben", 900
    other.score("typing/en/time/30", 61.4, accuracy=97)
    other.score("typing/en/time/30", 55.0, accuracy=95)
    other.score("typing/de+numbers/words/10", 30.0, accuracy=90)
    other.score("school/drill", 640, right=9, all=10)
    app.save.score("typing/en/time/30", 58.0, accuracy=99)
    app.save.score("school/drill", 700, right=10, all=10)
    app.save.score("school/boss", 500, right=8, all=12)
    app.everyone = lambda: [
        ("Test", True, app.save.data),
        ("Ben", False, other.data),
        ("Third", False, third.data),
    ]


def test_the_order_of_a_board(app):
    rivals(app)
    app.push(state := ScoresState(app, "typing/en/time/30"))
    assert [(row.name, row.points) for row in state.rows()] == [("Ben", 61.4), ("Test", 58.0)]
    press(app, pygame.K_SPACE)
    assert [row.points for row in state.rows()] == [61.4, 58.0, 55.0]
    assert any(board == "typing/de+numbers/words/10" for board, _ in state.entries)
    app.replace(state := ScoresState(app, "school/boss"))
    assert [(row.name, row.points) for row in state.rows()] == [("Test", 1200), ("Ben", 640)]
    app.replace(state := ScoresState(app))
    assert [row.name for row in state.rows()] == ["Ben"]


def test_every_board_opens_and_its_texts_fit(app, language):
    app.texts.language = language
    rivals(app)
    app.push(state := ScoresState(app))
    seen = set()
    for _ in TABS:
        for number, (board, text) in enumerate(state.entries):
            if not board:
                continue
            assert len(text) * state.char_width(7.5) < 150, text
            state.menu.selected = number
            app.frame([], 0.016)
            assert number in state.menu.rects
            seen.add(board)
            for row in state.rows():
                small = len(state.info(row) + state.date("2026-12-22")) + 3
                assert small * state.char_width(6) < 200
        press(app, pygame.K_RIGHT)
    assert len(seen) > 24 + 15 + 25
    assert state.tabs()[0].left > 180


def test_the_mouse_opens_an_area(app):
    app.push(state := ScoresState(app))
    app.frame([], 0.016)
    where = app.view.to_screen(state.tabs()[0].center)
    app.frame([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=where, button=1)], 0.016)
    assert state.tab == 0


def test_the_boards_are_reached_from_buildings_and_the_arcade(app):
    rivals(app)
    app.push(BuildingState(app, app.course.by_id["school"]))
    press(app, pygame.K_TAB)
    assert app.states[-1].board == "chapter/school"
    press(app, pygame.K_ESCAPE)
    app.push(ArcadeState(app))
    press(app, pygame.K_TAB)
    assert app.states[-1].board == "arcade/drill/10"
    press(app, pygame.K_ESCAPE, pygame.K_UP, pygame.K_RETURN)
    assert isinstance(app.states[-1], ScoresState)


def test_the_notes_of_a_building_do_not_cover_the_titles(app, language):
    app.texts.language = language
    for chapter in app.course.chapters:
        for name in scores.boards_of(chapter):
            app.save.score(name, 1000)
        app.save.options["free_play"] = True
        state = BuildingState(app, chapter)
        for entry in state.entries:
            if entry[0] != "heading":
                label = len(state.label(entry)) * state.char_width(8)
                assert label + len(state.note(entry)) * state.char_width(7) < 262, state.label(entry)


def test_waiting_is_not_needed(app):
    """The lines game runs a program at the end of a round, and still gives points."""
    from pyquest.states.games import GAMES

    app.push(game := GAMES["lines"](app, app.course.by_id["workshop"]))
    press(app, pygame.K_RETURN)
    solve(app, game)
    wait_for(app, lambda: game.phase == "result" or game.feedback)
    if game.phase != "result":
        press(app, pygame.K_RETURN)
    assert game.points > 700
