"""The project screen: run, stop, type input, check, and never lose the player's code."""

import os

import pygame
from helpers import press, type_text, wait_for

from pyquest.states.project import ProjectState, plot_state


def open_project(app, project_id):
    chapter, project = next((c, p) for c in app.course.chapters for p in c.projects if p.id == project_id)
    state = ProjectState(app, project, chapter)
    app.push(state)
    app.frame([], 0.016)
    return state


def console(state) -> str:
    return "".join(text for _, text in state.console)


def test_a_solution_passes_and_gives_xp(app, language):
    app.texts.language = language
    state = open_project(app, "bmi")
    press(app, pygame.K_F6)
    wait_for(app, lambda: state.check.done)
    assert not state.check.passed and app.save["xp"] == 0
    state.editor.set_text(state.project.solution["main.py"])
    press(app, pygame.K_F6)
    wait_for(app, lambda: state.check.done)
    app.frame([], 0.016)
    assert state.check.passed and "bmi" in app.save["projects"] and app.save["xp"] >= 100


def test_a_program_can_ask_questions(app):
    state = open_project(app, "bmi")
    state.editor.set_text('name = input("Name? ")\nprint("Hi", name)\n')
    press(app, pygame.K_F5)
    wait_for(app, lambda: "Name?" in console(state))
    type_text(app, "Zoë")
    press(app, pygame.K_RETURN)
    wait_for(app, lambda: not state.process)
    assert "Hi Zoë" in console(state)


def test_an_endless_program_can_be_stopped(app):
    state = open_project(app, "bmi")
    state.editor.set_text("while True:\n    pass\n")
    press(app, pygame.K_F5)
    app.frame([], 0.016)
    program = state.process.process
    press(app, pygame.K_F5)
    assert state.process is None
    assert program.wait(5) is not None


def test_a_flood_of_output_does_not_freeze_the_game(app):
    state = open_project(app, "bmi")
    state.editor.set_text('while True:\n    print("x" * 100)\n')
    press(app, pygame.K_F5)
    wait_for(app, lambda: not state.process)


def test_the_line_of_an_error_is_marked(app):
    state = open_project(app, "bmi")
    state.editor.set_text('x = 1\nprint(int("a"))\n')
    press(app, pygame.K_F5)
    wait_for(app, lambda: not state.process)
    assert state.error_line == ("main.py", 2)
    for _ in range(30):  # scrolling back in the console
        app.frame([pygame.event.Event(pygame.MOUSEWHEEL, y=1, x=0)], 0.016)


def test_code_is_saved_when_you_leave_and_loaded_from_outside(app):
    state = open_project(app, "bmi")
    state.editor.set_text("print(1)\n")
    press(app, pygame.K_ESCAPE)
    state = open_project(app, "bmi")
    assert state.editor.text == "print(1)\n"
    file = state.folder.path / "main.py"
    file.write_text("print(2)\n", encoding="utf-8")
    os.utime(file, (1, 1))
    for _ in range(60):
        app.frame([], 0.03)
    assert state.editor.text == "print(2)\n"


def test_your_changes_win_over_changes_from_outside(app):
    state = open_project(app, "bmi")
    type_text(app, "# mine")
    file = state.folder.path / "main.py"
    file.write_text("print(3)\n", encoding="utf-8")
    os.utime(file, (1, 1))
    for _ in range(60):
        app.frame([], 0.03)
    assert "# mine" in state.editor.text


def test_the_building_plot(app):
    app.push(plot_state(app))
    state = app.states[-1]
    press(app, pygame.K_F2)
    state.editor.set_text("print(6 * 7)\n")
    press(app, pygame.K_F5)
    wait_for(app, lambda: not state.process)
    assert "42" in console(state)


def test_the_own_highlighter_colours_the_editor(app):
    """After the Lighthouse, the player's own highlighter can colour the editor."""
    lighthouse = open_project(app, "highlighter")
    for name, text in lighthouse.project.solution.items():
        lighthouse.folder.write(name, text)
    app.pop()
    app.save.options["own_highlighter"] = True
    state = open_project(app, "bmi")
    assert state.painter
    for _ in range(100):
        app.frame([], 0.016)
