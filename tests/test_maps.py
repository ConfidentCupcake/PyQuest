"""Both maps: every door can be reached on foot, and doors open in the right order."""

import pygame
import pytest
from helpers import press

from pyquest.states.building import BuildingState
from pyquest.states.drill import BossState
from pyquest.states.ferry import FerryState
from pyquest.states.map import REACH, MapState


def reachable(state) -> set:
    """Every spot the player can walk to, on a grid of 4 pixels."""
    start = (round(state.x / 4), round(state.y / 4))
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for spot in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if spot not in seen and not state.hits(spot[0] * 4, spot[1] * 4):
                seen.add(spot)
                todo.append(spot)
    return seen


@pytest.mark.parametrize("name", ["town", "harbour", "island"])
def test_every_place_can_be_reached(app, name):
    state = MapState(app, name)
    spots = reachable(state)
    for place in state.map.places:
        if place.kind != "picture":
            distance = min(((x * 4 - place.x) ** 2 + (y * 4 - place.y) ** 2) ** 0.5 for x, y in spots)
            assert distance < REACH, place.name


@pytest.mark.parametrize("name", ["town", "harbour", "island"])
def test_every_chapter_has_a_door(app, name):
    doors = {p.name for p in MapState(app, name).map.places if p.kind == "door"}
    assert doors == {chapter.id for chapter in app.course.on_map(name)}


def stand_at(app, state, name: str) -> None:
    place = next(p for p in state.map.places if p.name == name)
    state.x, state.y = place.x, place.y


def test_a_closed_building_offers_the_boss_as_entry_test(app):
    state = MapState(app, "town")
    app.push(state)
    stand_at(app, state, "gym")
    press(app, pygame.K_RETURN)
    boss = app.states[-1]
    assert isinstance(boss, BossState) and boss.chapter.id == "school" and boss.unlocks.id == "gym"
    boss.reward()
    app.pop()
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], BuildingState)


def test_the_ferry_waits_for_the_lighthouse(app):
    state = MapState(app, "town")
    app.push(state)
    stand_at(app, state, "ferry")
    press(app, pygame.K_RETURN)
    assert app.states[-1] is state
    for chapter in app.course.on_map("town"):
        app.save["bosses"][chapter.id] = "2026-01-01"
        for project in chapter.projects:
            app.save["projects"][project.id] = "2026-01-01"
        for lesson in chapter.lessons:
            app.save["lessons"][f"{chapter.id}/{lesson.id}"] = "2026-01-01"
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], FerryState)


def test_walking_stops_at_walls(app):
    state = MapState(app, "town")
    app.push(state)
    for direction in (pygame.K_UP, pygame.K_LEFT):
        app.frame([pygame.event.Event(pygame.KEYDOWN, key=direction, mod=0)], 0.016)
        for _ in range(600):
            app.frame([], 0.03)
            assert not state.hits(state.x, state.y)
        app.frame([pygame.event.Event(pygame.KEYUP, key=direction, mod=0)], 0.016)


def test_the_own_game_gets_a_berth(app):
    harbour = MapState(app, "harbour")
    app.push(harbour)
    stand_at(app, harbour, "berth")
    assert harbour.near() is None
    file = app.project_dir / "shipyard" / "own_game" / "game.py"
    file.parent.mkdir(parents=True)
    file.write_text('TITLE = "Moon Boat"\n', encoding="utf-8")
    app.save["projects"]["own_game"] = "2026-01-01"
    harbour.enter()
    assert harbour.label(harbour.near())[0] == "Moon Boat"
    file.write_text('TITLE = "Moon', encoding="utf-8")  # broken in the middle of a change
    harbour.enter()
    app.frame([], 0.016)
