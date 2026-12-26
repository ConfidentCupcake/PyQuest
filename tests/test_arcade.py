"""The Arcade: every game is there, and the questions come only from the chosen topics."""

import pygame
import pytest
from helpers import press, solve, wait_for

from pyquest.states.arcade import MODES, ArcadeDrill, ArcadeState, TopicState, topics_for
from pyquest.states.game import GameState
from pyquest.states.golf import GolfMenu
from pyquest.states.map import MapState
from pyquest.states.message import MessageState
from pyquest.states.modes import DailyState
from pyquest.states.games import GAMES
from pyquest.states.scores import ScoresState
from pyquest.states.typing import TypingState


def test_the_door_leads_to_the_arcade_from_the_start(app):
    app.push(state := MapState(app, "town"))
    place = next(p for p in state.map.places if p.kind == "arcade")
    state.x, state.y = place.x, place.y
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], ArcadeState)


def test_every_row_opens_its_game(app, language):
    app.texts.language = language
    app.push(state := ArcadeState(app))
    games = [entry for entry in state.entries if entry[0] != "heading"]
    assert len(games) == len(GAMES) + len(MODES) + 3  # typing test, shooter, high scores
    for entry in games:
        state.open(entry)
        app.frame([], 0.016)
        assert isinstance(
            app.states[-1],
            (ScoresState, TypingState, TopicState, GameState, DailyState, MessageState, GolfMenu),
        )
        app.pop()


def test_questions_come_only_from_the_ticked_topics(app):
    app.push(state := TopicState(app, "drill"))
    state.chosen = {"gym", "market"}
    press(app, pygame.K_RETURN)
    game = app.states[-1]
    press(app, pygame.K_RETURN)
    assert {q["id"].split(":")[0] for q in game.round.tasks} == {"gym", "market"}
    assert len(game.round.tasks) == 10
    first = {q["id"] for q in game.round.tasks}
    game.begin()  # another round brings other questions
    assert not first & {q["id"] for q in game.round.tasks}


def test_all_questions_of_a_topic(app):
    chapter = app.course.by_id["gym"]
    game = ArcadeDrill(app, [chapter], False, 0)
    app.push(game)
    press(app, pygame.K_RETURN)
    assert {q["id"] for q in game.round.tasks} == {q["id"] for q in chapter.drills}


def test_a_round_can_be_won_and_gives_points_once(app):
    game = ArcadeDrill(app, [app.course.by_id["school"]], True, 10)
    app.push(game)
    assert not game.falls
    press(app, pygame.K_RETURN)
    while game.phase == "play":
        solve(app, game)
        press(app, pygame.K_RETURN)
    assert game.result and app.save["xp"] == 30
    assert "arcade/drill" in app.save["practice"]


def test_topics_are_ticked_with_keys_and_mouse_and_remembered(app):
    app.push(state := TopicState(app, "drill"))
    assert state.chosen == {"school"}  # at the start only the school is open
    press(app, pygame.K_SPACE)
    assert not state.chosen
    press(app, pygame.K_RETURN)
    assert app.states[-1] is state and state.note
    rect = state.rects()[1, 2]
    where = app.view.to_screen(rect.center)
    app.frame([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=where, button=1)], 0.016)
    assert state.chosen == {app.course.on_map("harbour")[2].id}
    press(app, pygame.K_ESCAPE)
    assert TopicState(app, "drill").chosen == state.chosen


@pytest.mark.parametrize("game", ["drill", *GAMES])
def test_the_selection_never_leaves_the_screen(app, game):
    app.push(state := TopicState(app, game))
    for code in (pygame.K_DOWN, pygame.K_RIGHT, pygame.K_UP, pygame.K_LEFT):
        for _ in range(20):
            press(app, code)
            assert (state.column, state.row) in state.rects()


@pytest.mark.parametrize("game", list(GAMES))
def test_all_topics_of_a_game_can_be_mixed(app, game):
    app.push(state := TopicState(app, game))
    state.chosen = {chapter.id for chapter in topics_for(app.course, game)}
    press(app, pygame.K_RETURN)
    playing = app.states[-1]
    press(app, pygame.K_RETURN)
    for _ in range(5):
        app.frame([], 0.016)
    assert playing.phase == "play"
    if getattr(playing, "process", None):
        wait_for(app, lambda: not playing.process)
