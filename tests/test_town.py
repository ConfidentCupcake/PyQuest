"""The growing map: stages, people, night, party, quests, outfits and the story."""

import pygame
import pytest
from helpers import press

from pyquest import looks
from pyquest.content import MASTER
from pyquest.states.looks import LooksState
from pyquest.states.map import MapState
from pyquest.states.project import ProjectState
from pyquest.states.story import StoryState
from pyquest.states.town import DAY, NIGHT, daylight
from pyquest.story import SCENES


def finish(app, *chapters) -> None:
    """Everything that a finished building needs."""
    for chapter in chapters:
        for lesson in chapter.lessons:
            app.save["lessons"][f"{chapter.id}/{lesson.id}"] = "2030-01-01"
        for project in chapter.projects:
            app.save["projects"][project.id] = "2030-01-01"
        app.save["bosses"][chapter.id] = "2030-01-01"


def master(app, chapter) -> None:
    for kind, rounds in chapter.games.items():
        for name in [bug.id for bug in rounds] if kind == "bug" else [f"{chapter.id}/{kind}"]:
            app.save["practice"][name] = "2030-01-01"
    app.save["practice"][f"{chapter.id}/drill"] = "2030-01-01"
    app.save["scores"][f"{chapter.id}/boss"] = [[MASTER, {}, "2030-01-01"]]


def test_the_four_stages_of_a_building(app):
    course, (school, gym, *_) = app.course, app.course.on_map("town")
    assert [course.stage(c, app.save) for c in (school, gym)] == ["open", "closed"]
    finish(app, school)
    assert [course.stage(c, app.save) for c in (school, gym)] == ["finished", "open"]
    master(app, school)
    assert course.stage(school, app.save) == "mastered"
    app.save["scores"][f"{school.id}/boss"][0][0] = MASTER - 1
    assert course.stage(school, app.save) == "finished"


def test_the_town_gets_livelier_and_celebrates_once(app):
    app.push(state := MapState(app, "town"))
    before, empty = len(state.walkers), state.town.lamps()
    assert not empty and not state.town.party
    town = app.course.on_map("town")
    finish(app, *town)
    for chapter in town:
        master(app, chapter)
    state.enter()
    app.frame([], 0.016)
    assert len(state.walkers) > before and len(state.town.lamps()) == len(town)
    assert state.town.party and app.save["parties"] == ["town"]
    for _ in range(160):
        app.frame([], 0.1)
    assert not state.town.party
    state.enter()
    assert not state.town.party


def test_day_and_night(app):
    assert daylight(12) == DAY and daylight(0) == daylight(23) == NIGHT
    for hour in range(0, 48):
        assert all(0 <= part <= 255 for part in daylight(hour / 2))
    app.push(state := MapState(app, "town"))
    canvas = pygame.Surface((480, 270))
    canvas.fill((200, 200, 200))
    state.town.draw_night(canvas, 0, 0, hour=23)
    assert canvas.get_at((470, 260))[0] < 100 < canvas.get_at((round(state.x), round(state.y) - 8))[0]
    app.save.options["night"] = False
    canvas.fill((200, 200, 200))
    state.town.draw_night(canvas, 0, 0, hour=23)
    assert canvas.get_at((470, 260))[0] == 200


def test_quests_wait_until_their_topics_are_known(app):
    app.push(state := MapState(app, "town"))
    assert not [p for p in state.map.places if p.kind == "quest"]
    finish(app, *app.course.on_map("town")[:5])
    state.enter()
    waiting = [p.name for p in state.map.places if p.kind == "quest"]
    assert waiting == ["tickets", "shopping_sort"]


def test_every_quest_can_be_reached_and_solved(app):
    app.save.options["free_play"] = True
    for quest in app.course.quests:
        app.push(state := MapState(app, quest.quest["map"]))
        place = next(p for p in state.map.places if p.name == quest.id)
        assert not state.map.is_blocked(place.x, place.y), quest.id
        doors = [p for p in state.map.places if p is not place and p.kind != "picture"]
        assert min(abs(p.x - place.x) + abs(p.y - place.y) for p in doors) > 14, quest.id
        state.x, state.y = place.x, place.y
        assert state.near() is place
        press(app, pygame.K_RETURN)
        assert isinstance(app.states[-1], ProjectState)
        press(app, pygame.K_ESCAPE)
        app.save["quests"][quest.id] = "2030-01-01"
        app.frame([], 0.016)
        app.pop() if len(app.states) > 1 else app.states.clear()


@pytest.mark.parametrize("name", looks.LOOKS)
def test_every_outfit_has_a_picture_and_a_way_to_get_it(app, name):
    assert app.art.character(name, "left").get_size() == (16, 16)
    assert app.texts.t(f"look_{name}") != f"look_{name}"
    if name in looks.XP:
        app.save["xp"] = looks.XP[name] - 1
        assert not looks.is_open(name, app.course, app.save)
        app.save["xp"] += 1
    elif name in looks.SPECIAL:
        what, count = looks.SPECIAL[name]
        assert not looks.is_open(name, app.course, app.save)
        if what in ("bosses", "quests"):
            app.save[what].update({str(n): "" for n in range(count)})
        elif what == "rush":
            app.save["practice"]["arcade/rush"] = ""
        else:
            finish(app, *app.course.on_map(what))
    assert looks.is_open(name, app.course, app.save)


def test_choosing_an_outfit(app):
    app.push(state := MapState(app, "town"))
    app.save["xp"] = 200
    state.enter()
    assert "Villager" in app.save["looks"] and state.note
    press(app, pygame.K_c)
    assert isinstance(app.states[-1], LooksState)
    app.states[-1].menu.selected = looks.LOOKS.index("Samurai")
    press(app, pygame.K_RETURN)  # 12000 XP are missing
    assert app.hero == "Boy" and isinstance(app.states[-1], LooksState)
    app.states[-1].menu.selected = looks.LOOKS.index("Villager")
    press(app, pygame.K_RETURN)
    assert app.hero == "Villager" and app.states[-1] is state


def test_every_scene_comes_once_and_can_be_skipped(app):
    app.save["story"] = []
    finish(app, *app.course.chapters)
    seen = []
    for name in ("town", "harbour", "island"):
        if not app.course.on_map(name):
            continue
        app.push(MapState(app, name))
        while isinstance(app.states[-1], StoryState):
            scene = app.states[-1]
            seen.append(scene.scene["when"])
            app.frame([], 0.016)
            if len(seen) % 2:
                press(app, pygame.K_ESCAPE)
            else:
                while app.states[-1] is scene:
                    press(app, pygame.K_RETURN)
    expected = [s["when"] for s in SCENES if "island" not in s["when"] or app.course.on_map("island")]
    assert sorted(seen) == sorted(expected)
    assert sorted(app.save["story"]) == sorted(expected)
