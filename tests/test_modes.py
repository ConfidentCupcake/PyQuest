"""The special rounds: endless boss, survival, boss rush, daily challenge, placement test, code golf."""

import ast
import random

import pygame
import pytest
from helpers import press, solve, type_text, wait_for

from pyquest import skills
from pyquest.games import endless, golf, rules
from pyquest.states import modes
from pyquest.states.arcade import ArcadeState, TopicState
from pyquest.states.building import BuildingState
from pyquest.states.certificate import CertificateState, finished_maps
from pyquest.states.endless import ENDLESS
from pyquest.states.golf import GolfMenu, GolfState, characters, earned
from pyquest.states.map import MapState
from pyquest.states.message import MessageState
from pyquest.states.progress import ProgressState
from pyquest.states.scores import ScoresState
from pyquest.states.skills import SkillsState
from pyquest.states.title import TitleState

ENTER = pygame.K_RETURN


def answer(app, state, right: bool = True) -> None:
    """Answer one question and close the feedback."""
    type_text(app, state.round.task["answer"].replace("\n", " ") if right else "no idea")
    press(app, ENTER)
    assert state.feedback[0] == right, (state.round.task, state.feedback)
    press(app, ENTER)


def lose(app, state) -> None:
    while state.phase == "play":
        answer(app, state, False)


# --- endless boss --------------------------------------------------------------------------
def test_the_endless_boss_gets_faster_and_never_ends(app):
    chapter = app.course.by_id["market"]
    app.push(state := modes.EndlessState(app, chapter))
    press(app, ENTER)
    first, times = state.round.task, {}
    for number in range(42):  # more questions than the building has
        if number % 5 == 0:
            state.round.tasks[state.round.index] = {**first}  # the same question, so the time is comparable
            times[state.stage] = state.seconds
        answer(app, state)
    assert state.stage == 9 and state.phase == "play"
    assert list(times.values()) == sorted(times.values(), reverse=True) and times[2] < times[1]
    lose(app, state)
    assert state.result and app.save.best("market/endless") == 420
    assert app.save["scores"]["market/endless"][0][1] == {"right": 42, "stage": 9}


def test_the_speed_has_an_end_and_calm_mode_keeps_it(app):
    app.push(state := modes.EndlessState(app, app.course.by_id["market"]))
    press(app, ENTER)
    state.round.index = 0
    task = state.round.task
    lines = task.get("code", "").count("\n") * 6
    state.round.tasks += [task] * 500
    state.round.index = 500
    assert state.seconds == pytest.approx(28 * 0.4 + lines)
    app.save.options["calm"] = True
    assert state.seconds == (28 - 4 + 4 + lines) * 2


def test_questions_get_harder_and_do_not_repeat_too_soon(app):
    app.push(state := modes.EndlessState(app, app.course.by_id["factory"]))
    press(app, ENTER)
    for _ in range(30):
        answer(app, state)
    asked = state.round.tasks[:30]
    assert len({q["id"] for q in asked}) == 30
    assert all(q.get("level", 1) == 1 for q in asked[:5])
    assert sum(q.get("level", 1) for q in asked[10:20]) > 24


def test_the_second_lap_brings_other_values(app):
    questions = [q for q in app.course.by_id["gym"].drills if q["kind"] == "value"][:4]
    source = modes.Source(questions, 1)
    first = [source.next(lambda q: 0) for _ in range(4)]
    second = [source.next(lambda q: 0) for _ in range(4)]
    assert {q["id"] for q in first} == {q["id"] for q in second}
    assert {q["code"] for q in first} != {q["code"] for q in second}


def test_the_endless_boss_waits_behind_the_beaten_one(app):
    chapter = app.course.by_id["school"]
    assert ("game", "endless") not in BuildingState(app, chapter).entries
    app.save["bosses"]["school"] = "2026-01-01"
    app.push(state := BuildingState(app, chapter))
    state.open(("game", "endless"))
    assert isinstance(app.states[-1], modes.EndlessState)


def test_the_endless_boss_of_the_arcade_uses_the_ticked_topics(app):
    app.push(state := ArcadeState(app))
    state.open(("mode", "endless"))
    assert isinstance(app.states[-1], TopicState)
    app.states[-1].chosen = {"gym"}
    press(app, ENTER)
    playing = app.states[-1]
    assert isinstance(playing, modes.EndlessState) and playing.board == "arcade/endless"
    press(app, ENTER)
    assert playing.round.task["id"].startswith("gym:")


def test_changed_programs_never_wait_forever(app):
    """A changed copy of a program with a queue could wait for something that never comes."""
    for code in ("import queue\nqueue.Queue().get()", "input()", "open('new.txt', 'w')"):
        assert modes.judge.run(code, "error") is None
    question = next(q for q in app.course.by_id["station"].drills if "maxsize=1" in q.get("code", ""))
    assert modes.judge.similar(question, modes.random.Random(1)) is None


# --- survival ------------------------------------------------------------------------------------
def test_survival_offers_help_after_ten_right_answers(app):
    app.save.options["free_play"] = True
    app.push(state := modes.SurvivalState(app))
    press(app, ENTER)
    answer(app, state, False)
    for _ in range(10):
        answer(app, state)
    assert isinstance(app.states[-1], modes.HelpState)
    press(app, ENTER)  # a heart
    assert app.states[-1] is state and state.round.lives == 3
    for _ in range(10):
        answer(app, state)
    helps = app.states[-1]
    assert helps.menu.selected == 1  # all hearts are there, so this row cannot be chosen
    press(app, pygame.K_DOWN, ENTER)
    assert state.skips == 1
    number = state.round.index
    press(app, pygame.K_TAB)
    assert state.skips == 0 and state.round.index == number + 1 and state.round.lives == 3
    lose(app, state)
    assert app.save.best("arcade/survival") == 200


def test_more_time_lasts_for_ten_questions(app):
    app.push(state := modes.SurvivalState(app))
    press(app, ENTER)
    state.round.tasks += [state.round.task] * 20
    before = state.seconds
    state.slow = 10
    assert state.seconds == before * 1.5
    for _ in range(9):
        answer(app, state)
    assert state.slow == 1


def test_survival_gets_harder(app):
    app.save.options["free_play"] = True
    app.push(state := modes.SurvivalState(app))
    press(app, ENTER)
    found = []
    for number in range(60):
        found.append(state.difficulty(state.round.tasks[-1]))
        state.round.tasks.append(state.round.source(number + 1))
    assert sum(found[:10]) / 10 < 1.6 and sum(found[-10:]) / 10 > 3.2


def test_only_open_topics_are_asked(app):
    assert {q["id"].split(":")[0] for q in modes.SurvivalState(app).chapter.drills} == {"school"}


# --- boss rush --------------------------------------------------------------------------------------
def test_the_rush_needs_a_beaten_boss(app):
    app.push(state := ArcadeState(app))
    state.open(("mode", "rush"))
    assert isinstance(app.states[-1], MessageState)


def test_all_beaten_bosses_in_a_row(app):
    app.save["bosses"].update(school="2026-01-01", market="2026-01-02")
    app.push(state := modes.RushState(app))
    press(app, ENTER)
    assert state.foe == app.course.by_id["school"].boss and len(state.round.tasks) == 8
    for _ in range(4):
        answer(app, state)
    assert isinstance(app.states[-1], MessageState)
    press(app, ENTER)
    assert state.foe == app.course.by_id["market"].boss
    for _ in range(4):
        answer(app, state)
    assert state.phase == "result" and state.result
    points, info, _ = app.save["scores"]["arcade/rush"][0]
    assert 80 <= points <= 119 and info["beaten"] == 2


# --- daily challenge ------------------------------------------------------------------------------------
def test_everybody_gets_the_same_questions_on_a_day(app, course):
    for version in modes.VERSIONS:
        first = [q["id"] for q in modes.daily_questions(app.course, "2026-12-25", version)]
        assert first == [q["id"] for q in modes.daily_questions(course, "2026-12-25", version)]
        assert first != [q["id"] for q in modes.daily_questions(course, "2026-12-26", version)]
        assert len(set(first)) == 10
    beginner = modes.daily_questions(course, "2026-12-25", "beginner")
    assert all(course.by_id[q["id"].split(":")[0]].order <= 6 for q in beginner)


def test_only_the_first_try_counts(app):
    day = app.save.today()
    app.push(menu := modes.DailyState(app))
    press(app, ENTER)
    state = app.states[-1]
    press(app, ENTER)
    assert app.save["daily"]["beginner"][day] == 0  # begun is played
    while state.phase == "play":
        answer(app, state)
    points = app.save["daily"]["beginner"][day]
    assert points > 700 and app.save.best(f"daily/{day}/beginner") == points
    xp = app.save["xp"]
    state.begin()
    assert state.board == ""
    lose(app, state)
    assert app.save["daily"]["beginner"][day] == points and app.save["xp"] == xp
    assert menu.streak() == 1


def test_leaving_a_daily_round_uses_up_the_try(app):
    app.push(state := modes.DailyRound(app, "expert"))
    press(app, ENTER, pygame.K_ESCAPE)
    press(app, pygame.K_DOWN, ENTER)  # start again
    assert state.phase == "play" and not state.counts


def test_the_streak_counts_days_in_a_row(app):
    state = modes.DailyState(app)
    assert state.streak() == 0
    for back in (-1, -2, -4):
        app.save["daily"]["expert"][app.save.after(back)] = 10
    assert state.streak() == 2


def test_the_calendar_shows_a_year(app, language):
    app.texts.language = language
    app.push(state := modes.DailyState(app))
    for _ in range(20):
        press(app, pygame.K_LEFT)
    now = app.save.today()
    assert (state.year * 12 + state.month) == int(now[:4]) * 12 + int(now[5:7]) - 12
    for _ in range(20):
        press(app, pygame.K_RIGHT)
    assert f"{state.year}-{state.month:02}" == now[:7]


# --- placement test -------------------------------------------------------------------------------
@pytest.mark.parametrize("known", [0, 1, 4, 8, 12, 15])
def test_the_placement_test_finds_the_right_building(app, known):
    """Somebody who knows exactly the first buildings begins near the next one."""
    app.push(state := modes.PlacementState(app))
    press(app, ENTER)
    while state.phase == "play":
        order = app.course.by_id[state.round.task["id"].split(":")[0]].order
        if order <= known:
            answer(app, state)
        else:
            press(app, ENTER, ENTER)
    result = state.round.result
    assert abs(result - max(1, min(15, known + 1))) <= 1, (known, result, state.round.places)
    town = app.course.on_map("town")
    assert all(app.course.is_open(c, app.save) for c in town[:result])
    assert not any(app.course.is_open(c, app.save) for c in town[result:])
    assert app.save["skipped"] == [c.id for c in town[: result - 1]]
    assert app.save["xp"] == 0 and not app.course.finished(town[0], app.save)


def test_new_players_are_asked_once(app):
    app.save["placement"] = ""
    app.push(state := TitleState(app))
    press(app, ENTER)
    assert isinstance(app.states[-1], modes.OfferState)
    press(app, pygame.K_DOWN, ENTER)
    assert isinstance(app.states[-1], modes.PlacementState) and isinstance(app.states[-2], MapState)
    app.pop()
    app.pop()
    assert app.states[-1] is state
    press(app, ENTER)
    assert isinstance(app.states[-1], MapState)


def test_negative_numbers_do_not_stop_the_steps():
    assert rules.steps("2 - 5 + 10") == ["2 - 5 + 10", "-3 + 10", "7"]
    assert rules.steps("-4 + 6 * 3")[-1] == "14"


def test_the_steps_get_smaller():
    question = {"kind": "text", "answer": "x", "id": "q"}
    game = rules.Placement(lambda place: question, 15)
    for typed in ("x", "x", "y", "x", "y", "x"):
        game.answer(typed)
        game.next()
    assert game.places == [3, 7, 11, 9, 10, 9]


# --- code golf ------------------------------------------------------------------------------------
@pytest.mark.parametrize("place", ["short", "clear"])
@pytest.mark.parametrize("number", range(len(golf.TASKS)))
def test_golf_solutions_work(app, number, place):
    task = golf.TASKS[number]
    app.push(state := GolfState(app, task))
    press(app, ENTER)
    state.editor.set_text("# a comment is free\n" + task[place] + "\n\n")
    assert state.count == len(task[place])
    press(app, pygame.K_F5)
    wait_for(app, lambda: not state.messages)
    assert state.feedback and state.feedback[0], state.note
    press(app, ENTER)
    app.frame([], 0.016)
    assert characters(app.save, task) == len(task[place])
    assert earned(app.save, task) == (3 if place == "short" else 1)
    assert app.save["scores"]["arcade/golf"][0][1]["medals"] == 1


def test_wrong_and_broken_programs_are_explained(app):
    app.push(state := GolfState(app, golf.TASKS[1]))
    press(app, ENTER)
    for code, part in (("print(input())", "python"), ("print(inputt())", "NameError"), ("print(", "Error")):
        state.editor.set_text(code)
        press(app, pygame.K_F5)
        wait_for(app, lambda: not state.messages)
        assert not state.feedback and part in state.note, state.note


def test_what_counts_as_a_character():
    assert golf.size("x = 1  # one\n\n\ny=2   \n") == len("x = 1\ny=2")
    assert golf.size('print("#")') == 10
    assert golf.size("print('a") == 8  # unfinished code


def test_the_golf_menu_opens_tasks_and_scores(app):
    app.push(state := GolfMenu(app))
    press(app, pygame.K_DOWN, pygame.K_TAB)
    assert isinstance(app.states[-1], ScoresState)
    assert app.states[-1].board == f"golf/{golf.TASKS[1]['id']}"
    press(app, pygame.K_ESCAPE, ENTER)
    assert app.states[-1].problem is state.task


# --- skills and certificate -----------------------------------------------------------------------
def test_skills_rise_with_answers_and_fade_with_time(app):
    day, chapter = ["2026-01-01"], app.course.by_id["gym"]
    app.save.today = lambda: day[0]
    assert skills.strength(chapter, app.save) is None
    for question in chapter.drills[:10]:
        app.save.right(question["id"])
    assert skills.strength(chapter, app.save) == 1
    assert skills.strongest(app.course, app.save) == [chapter]
    app.save.miss(chapter.drills[0]["id"])
    assert skills.strength(chapter, app.save) == pytest.approx(0.95)
    day[0] = "2027-01-01"
    assert skills.strength(chapter, app.save) == pytest.approx(0.95 * skills.LEAST)
    assert skills.weakest(app.course, app.save) == [chapter]


def test_the_skills_lead_to_the_drill(app, language):
    app.texts.language = language
    app.save.right(app.course.by_id["school"].drills[0]["id"])
    app.push(ProgressState(app))
    press(app, ENTER)
    state = app.states[-1]
    assert isinstance(state, SkillsState) and state.chapter.id == "school"
    press(app, pygame.K_RIGHT, ENTER)
    assert app.states[-1] is state  # the Harbour is still closed
    press(app, pygame.K_LEFT, ENTER)
    assert app.states[-1].chapter.id == "school"


def test_the_certificate_is_a_picture(app, language, tmp_path):
    app.texts.language, app.project_dir = language, tmp_path / "projects"
    assert not finished_maps(app)
    for chapter in app.course.on_map("town"):
        app.save["bosses"][chapter.id] = "2026-02-03"
        app.save["lessons"].update({f"{chapter.id}/{lesson.id}": "" for lesson in chapter.lessons})
        app.save["projects"].update({p.id: "" for p in chapter.projects})
    assert finished_maps(app) == ["town"]
    app.push(ProgressState(app))
    press(app, pygame.K_c)
    state = app.states[-1]
    assert isinstance(state, CertificateState)
    state.entry.clear()
    type_text(app, "Zoë / Ada")
    press(app, ENTER)
    assert state.path.parent == tmp_path / "certificates" and state.path.name == "pyquest_town_Zoë_Ada.png"
    assert pygame.image.load(state.path).get_size() == (2338, 1654)
    press(app, ENTER)
    assert state not in app.states


# --- games without an end --------------------------------------------------------------
def test_made_up_tasks_are_always_playable():
    dice = random.Random(3)
    for stage in range(1, 9):
        for _ in range(300):
            assert rules.Sorter.type_of(endless.value(dice, stage)) in rules.TYPES
            result = rules.evaluate(ast.parse(endless.expression(dice, stage), mode="eval"))
            assert 0 < result <= 60 and result * 2 == int(result * 2)
            task = endless.cut(dice, stage)
            hit = [task["data"][n] for n in rules.Slices.wanted(task)]
            real = eval(f"data[{task['slice']}]", {"data": task["data"]})
            assert hit and hit == (list(real) if ":" in task["slice"] else [real])


@pytest.mark.parametrize("name", ENDLESS)
def test_endless_mini_games(app, name):
    app.push(state := ENDLESS[name](app))
    press(app, pygame.K_RETURN)
    for _ in range(26):
        assert state.phase == "play"
        solve(app, state)
        app.frame([], 0.016)
        if state.feedback:
            assert state.feedback[0]
            press(app, pygame.K_RETURN)
    assert state.stage == 26 // state.STAGE + 1 and state.pace < 1
    while state.phase == "play":  # without an answer the time runs out
        app.frame([], 0.5)
        if state.feedback:
            press(app, pygame.K_RETURN)
    assert state.result and app.save.best(f"arcade/{name}") >= 260
    assert f"arcade/{name}" in app.save["practice"]


@pytest.mark.parametrize("name", ENDLESS)
def test_endless_mini_games_wait_in_calm_mode(app, name):
    app.save["arcade"]["calm"] = True
    app.push(state := ENDLESS[name](app))
    press(app, pygame.K_RETURN)
    assert state.pace == 1
    if name != "endless_sorter":
        app.frame([], 500)
        assert state.phase == "play" and not state.feedback
