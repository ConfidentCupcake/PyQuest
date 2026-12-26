"""Whether all texts fit on the screen. The code of the course is checked by tools/validate.py."""

from pyquest.states.base import State
from pyquest.states.drill import QUESTION
from pyquest.states.game import GameState
from pyquest.ui.rich import measure


def test_every_text_fits(app, language):
    """Measures everything that has no scrolling, in both languages."""
    app.texts.language = language
    state, bad = State(app), []

    def fits(place, text, width, height, size):
        used = measure(app, text, width, size)
        if used > height:
            bad.append(f"{place}: {used:.0f} of {height} high: {text[:70]!r}")

    for chapter in app.course.chapters:
        fits(chapter.id, state.pick(chapter.greeting), 138, 112, 8)
        for number, question in enumerate(chapter.drills, 1):
            place, code = f"{chapter.id} question {number}", question.get("code", "")
            ask = state.pick(question.get("ask")) or state.t(f"ask_{question['kind']}")
            used = measure(app, ask, QUESTION.w - 20, 8.5)
            size = state.code_size(code, QUESTION.w - 20, QUESTION.h - 20 - used, 9)
            if size < 6:
                bad.append(f"{place}: the code would be only {size:.1f} high")
            answer = question["answer"].replace("\n", " / ")
            fits(
                place,
                f"{state.t('answer_was', answer=f'`{answer}`')}\n{state.pick(question['why'])}",
                340,
                33,
                8,
            )
        for name in chapter.games:
            if name == "bug":
                continue
            game = GameState(app, chapter)
            game.name = name
            fits(f"{chapter.id} {name} rules", game.rules_text(), 328, 112, 8)
            fits(f"{chapter.id} {name} goal", f"{state.t('goal')}: {state.t(f'goal_{name}')}", 328, 26, 8.5)
            for spec in chapter.games[name]:
                if name in ("machine", "trap"):
                    fits(f"{chapter.id} {name} task", state.pick(spec["task"]), 196, 92, 7.5)
                code = spec.get("code", "")
                if name in ("trace", "scope", "stack") and code:
                    width, height = {"trace": (272, 166), "scope": (242, 146), "stack": (234, 110)}[name]
                    if state.code_size(code, width, height) < 6:
                        bad.append(f"{chapter.id} {name}: code too small: {code[:40]!r}")
                if name == "lines" and max(map(len, code.split("\n"))) > 60:
                    bad.append(f"{chapter.id} lines: too wide")
        for lesson in chapter.lessons:
            title = app.fonts.bold(12 * 4).size(state.pick(lesson.title))[0] / 4
            if title > 345:
                bad.append(f"{chapter.id}/{lesson.id}: the title is {title} wide")
            for page in lesson.pages:
                for block in page:
                    code = getattr(block, "text", None)
                    if code and state.code_size(code, 406, 10**6) < 6:
                        bad.append(f"{chapter.id}/{lesson.id}: a line of code is too long")
    assert not bad, "\n" + "\n".join(bad)
