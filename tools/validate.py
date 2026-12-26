"""Checks the whole course with real Python. Run: python -m tools.validate [chapter ...] [glossary]

Every question is answered by Python itself, every example runs, every solution has to pass its
project's checks, every starter file has to fail them, and both languages have to be complete.
"""

import ast
import builtins
import contextlib
import io
import itertools
import json
import re
import subprocess
import sys
import tempfile
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pyquest.story import SCENES
from pyquest import settings
from pyquest.content import Code, Course
from pyquest.games import crafts, git, golf, island, judge, rules
from pyquest.glossary import Glossary
from pyquest.ui.rich import PIECE
from pyquest.runner.python import HERE, command, has_package

MARK = "@@PQ"

# What a chapter introduces. Earlier chapters of the town must not use it in code.
FIRST_USE = {
    ast.If: 3,
    ast.IfExp: 3,
    ast.Match: 3,
    ast.List: 4,
    ast.For: 5,
    ast.While: 5,
    ast.Try: 5,
    ast.Subscript: 4,
    ast.Import: 4,
    ast.ImportFrom: 4,
    ast.FunctionDef: 6,
    ast.Return: 6,
    ast.Dict: 8,
    ast.Set: 8,
    ast.ListComp: 8,
    ast.Global: 9,
    ast.Assert: 9,
    ast.ClassDef: 10,
    ast.Raise: 10,
    ast.With: 11,
    ast.DictComp: 12,
    ast.SetComp: 12,
    ast.GeneratorExp: 12,
    ast.Lambda: 12,
    ast.Yield: 12,
    ast.YieldFrom: 12,
    ast.Nonlocal: 16,
    ast.AsyncFunctionDef: 19,
    ast.Starred: 16,
}


def too_early(code: str, order: int) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    return sorted({type(node).__name__ for node in ast.walk(tree) if FIRST_USE.get(type(node), 0) > order})


def run(code: str, inputs=(), cwd=None) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        script = Path(folder) / "example.py"
        script.write_text(code, encoding="utf-8")
        return subprocess.run(
            command(sys.executable, script),
            input="".join(f"{i}\n" for i in inputs),
            capture_output=True,
            encoding="utf-8",
            timeout=20,
            cwd=cwd or folder,
        )


def value_of(code: str):
    """The value of the last line, after running the lines before it."""
    *before, last = code.split("\n")
    space = {}
    exec("\n".join(before), space)
    return eval(last, space)


def check_question(question: dict) -> str | None:
    kind, code, answer = question["kind"], question.get("code", ""), question["answer"]
    if kind == "type":
        real = type(value_of(code)).__name__
    elif kind == "value":
        real = repr(value_of(code))
    elif kind == "prints":
        with contextlib.redirect_stdout(io.StringIO()) as out:
            exec(code, {"__name__": "__main__"})
        real = "\n".join(line.rstrip() for line in out.getvalue().strip().split("\n"))
    elif kind == "error":
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(code, {"__name__": "__main__"})
            real = "no error"
        except Exception as error:
            real = type(error).__name__
    else:
        options = question.get("options")
        return None if not options or answer in options else f"{answer!r} is not among the options"
    if real != answer:
        return f"Python says {real!r}, the file says {answer!r}"
    return None if rules.question_right(question, real) else "the right answer would not be accepted"


def project_results(project, files: dict) -> tuple[bool, bool, list]:
    """Run a project's checks on some files: (passed, extra goals passed, failures)."""
    with (
        tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder,
        tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work,
    ):
        for name, text in {**project.data, **files}.items():
            (Path(folder) / name).write_text(text, encoding="utf-8")
        tests = Path(work) / "tests.py"
        tests.write_text(project.tests, encoding="utf-8")
        try:
            done = subprocess.run(
                command(sys.executable, HERE / "pq.py", folder, tests),
                input="",
                cwd=folder,
                capture_output=True,
                encoding="utf-8",
                timeout=90,
            )
        except subprocess.TimeoutExpired:
            return False, False, ["timeout"]
        messages = [
            json.loads(line[len(MARK) :]) for line in done.stdout.splitlines() if line.startswith(MARK)
        ]
        results = [m["result"] for m in messages if "result" in m]
        failures = [f"{r['name']['en']}: {r['message']['en']}" for r in results if not r["ok"]]
        if not any("finished" in m for m in messages):
            failures.append("did not finish: " + done.stderr.strip()[-300:])
        required = [r for r in results if not r["stretch"]]
        extra = [r for r in results if r["stretch"]]
        return (
            bool(required) and all(r["ok"] for r in required) and any("finished" in m for m in messages),
            all(r["ok"] for r in extra),
            failures,
        )


class Validator:
    def __init__(self, only=()):
        self.course = Course()
        self.chapters = [c for c in self.course.chapters if not only or c.id in only]
        self.problems, self.jobs, self.only = [], [], only

    def bad(self, place: str, text: str) -> None:
        self.problems.append(f"{place}: {text}")

    def pair(self, place: str, value) -> None:
        """Both languages must be there."""
        if not isinstance(value, dict) or any(not value.get(code) for code in settings.LANGUAGES):
            self.bad(place, f"text is missing in one language: {str(value)[:80]}")

    def early(self, place: str, chapter, code: str) -> None:
        found = too_early(code, chapter.order)
        if found:
            self.bad(place, f"uses {', '.join(found)} before it is taught")

    def run_all(self) -> list[str]:
        self.languages()
        if not self.only or "glossary" in self.only:
            self.glossary()
            self.golf()
        if not self.only or "quests" in self.only:
            self.quests()
            self.story()
        for chapter in self.chapters:
            self.pair(chapter.id, chapter.title)
            self.pair(chapter.id, chapter.greeting)
            for rule in chapter.rules:
                self.pair(f"{chapter.id} rules", rule)
            self.lessons(chapter)
            self.drills(chapter)
            self.games(chapter)
            for project in chapter.projects + chapter.games.get("bug", []):
                self.project(chapter, project)
        ids = [p.id for c in self.course.chapters for p in c.projects]
        if len(ids) != len(set(ids)):
            self.bad("projects", "two projects have the same id")
        with ThreadPoolExecutor(8) as pool:
            for place, text in filter(None, pool.map(lambda job: job(), self.jobs)):
                self.bad(place, text)
        return self.problems

    def quests(self) -> None:
        """Side quests may only use what their buildings and the ones before them have taught."""
        for quest in self.course.quests:
            last = max((self.course.by_id[name] for name in quest.quest["after"]), key=lambda c: c.order)
            self.pair(quest.id, quest.quest["ask"])
            if quest.quest["at"] not in self.course.by_id:
                self.bad(quest.id, "stands at a building that does not exist")
            self.project(last, quest)

    def story(self) -> None:
        for scene in SCENES:
            kind, _, name = scene["when"].partition(":")
            if kind == "boss" and name not in self.course.by_id:
                self.bad(scene["when"], "there is no such building")
            for line in scene["lines"]:
                self.pair(scene["when"], line["say"])

    def languages(self) -> None:
        tables = {}
        for code in settings.LANGUAGES:
            with open(settings.CONTENT_DIR / "i18n" / f"{code}.toml", "rb") as file:
                tables[code] = tomllib.load(file)
        en, de = tables["en"], tables["de"]
        for first, second, name in (
            (en, de, "de"),
            (de, en, "en"),
            (en["errors"], de["errors"], "de errors"),
        ):
            for key in first.keys() - second.keys():
                self.bad(f"i18n {name}", f"{key} is missing")
        for key in en.keys() & de.keys() - {"errors"}:
            if set(re.findall(r"{(\w+)}", en[key])) != set(re.findall(r"{(\w+)}", de[key])):
                self.bad("i18n", f"{key} has different placeholders")

    def golf(self) -> None:
        for task in golf.TASKS:
            place = f"golf {task['id']}"
            for name in ("title", "task"):
                self.pair(place, task[name])
            for name in ("short", "clear"):
                for given, wanted in zip(task["inputs"], task["outputs"], strict=True):
                    done = subprocess.run(
                        [sys.executable, "-X", "utf8", "-c", task[name]],
                        input=given,
                        capture_output=True,
                        encoding="utf-8",
                        timeout=20,
                    )
                    if done.returncode or not golf.same(done.stdout, wanted):
                        self.bad(place, f"the {name} solution prints {done.stdout!r} for {given!r}")

    def glossary(self) -> None:
        glossary = Glossary()
        lessons = {f"{c.id}/{lesson.id}" for c in self.course.chapters for lesson in c.lessons}
        for name, word in glossary.prose.items():
            if word is None or glossary.rank(word, name) > 1:
                self.bad("glossary mark", f"{name} belongs to no word")
        for word in glossary.words:
            place = f"glossary {word['term']}"
            self.pair(place, word)
            self.pair(place, word.get("bad"))
            if word["lesson"] not in lessons:
                self.bad(place, f"there is no lesson {word['lesson']}")

            def job(word=word, place=place):
                done = run(word["code"])
                if done.returncode or done.stdout.strip() != word["out"]:
                    return place, f"prints {done.stdout.strip()!r} {done.stderr[-100:]}"
                return None

            self.jobs.append(job)
        if len({word["term"] for word in glossary.words}) != len(glossary.words):
            self.bad("glossary", "a word exists twice")

    def lessons(self, chapter) -> None:
        if not chapter.lessons:
            self.bad(chapter.id, "has no lessons")
        for lesson in chapter.lessons:
            place = f"{chapter.id}/{lesson.id}"
            self.pair(place, lesson.title)
            for number, page in enumerate(lesson.pages, 1):
                if not page:
                    self.bad(f"{place} page {number}", "is empty")
                for block in page:
                    if not isinstance(block, Code):
                        self.pair(f"{place} page {number}", block)
                        continue
                    if block.mode != "show":
                        self.early(f"{place} page {number}", chapter, block.text)
                        self.jobs.append(lambda b=block, p=f"{place} page {number}": self.example(p, b))
            self.deeper(chapter, lesson, place)

    def deeper(self, chapter, lesson, place: str) -> None:
        """What it is for, line by line, typical mistakes, your turn and the extra pages."""
        more = lesson.deeper
        if not more:
            self.bad(place, "has no entry in deeper.md")
            return
        self.pair(f"{place} why", more.why)
        self.pair(f"{place} extra title", more.title)
        rows = [line for line in more.lines.text.split("\n") if line.strip()]
        for language, notes in more.notes.items():
            if len(notes) != len(rows) or not all(notes):
                self.bad(f"{place} lines", f"{len(rows)} lines, but {len(notes)} notes [{language}]")
        if set(more.notes) != {"en", "de"}:
            self.bad(f"{place} lines", "needs notes in both languages")
        blocks = [more.lines, *(block for page in more.mistakes + more.extra for block in page)]
        for block in blocks:
            if not isinstance(block, Code):
                self.pair(f"{place} deeper", block)
            elif block.mode == "predict":
                self.bad(f"{place} deeper", "predict only counts on the normal pages")
            elif block.mode != "show":
                self.early(f"{place} deeper", chapter, block.text)
                self.jobs.append(lambda b=block, p=f"{place} deeper {block.text!r}": self.example(p, b))
        for text in [block for block in blocks if not isinstance(block, Code)] + [more.why]:
            if any("`" in (m["bold"] or "") for words in text.values() for m in PIECE.finditer(words)):
                self.bad(f"{place} deeper", "code inside bold text is not shown as code")
        turn = more.turn
        self.pair(f"{place} turn", turn.task)
        self.early(f"{place} turn", chapter, turn.solution)
        for word in turn.needs:
            if word not in turn.solution or word in turn.starter:
                self.bad(f"{place} turn", f"{word!r} has to be in the solution and not in the starter")
        self.jobs.append(lambda: self.turn(f"{place} turn", turn))

    @staticmethod
    def turn(place: str, turn):
        """The solution always prints the same, and the starter is not a solution yet."""
        same = True
        for inputs in turn.inputs or [[]]:
            first, second = run(turn.solution, inputs), run(turn.solution, inputs)
            if first.returncode or not first.stdout.strip():
                return place, f"the solution fails or prints nothing: {first.stderr[-200:]}"
            if first.stdout != second.stdout:
                return place, "the solution prints something different every time"
            same = same and golf.same(run(turn.starter, inputs).stdout, first.stdout.rstrip())
        return (place, "the starter already solves it") if same else None

    @staticmethod
    def example(place: str, block):
        try:
            done = run(block.text, block.inputs)
        except subprocess.TimeoutExpired:
            return place, "example does not end"
        if (done.returncode != 0) != (block.mode == "error"):
            return place, f"example ended with {done.returncode}: {done.stderr.strip()[-200:]}"
        if block.mode == "predict" and done.stdout.strip().count("\n") > 3:
            return place, "too much output to predict"
        return None

    def drills(self, chapter) -> None:
        levels = [question.get("level", 1) for question in chapter.drills]
        if any(levels.count(level) < 3 for level in (1, 2, 3)) or set(levels) != {1, 2, 3}:
            self.bad(chapter.id, f"needs at least three questions of each level: {levels}")
        if len(chapter.drills) < 30:
            self.bad(chapter.id, f"has only {len(chapter.drills)} questions")
        seen = set()
        for question in chapter.drills:
            place = f"{chapter.id} question {question.get('code', question.get('ask'))!r}"
            if question["id"] in seen:
                self.bad(place, "exists twice")
            seen.add(question["id"])
            self.pair(place, question.get("why"))
            if "ask" in question:
                self.pair(place, question["ask"])
            self.early(place, chapter, question.get("code", ""))
            try:
                problem = check_question(question)
            except Exception as error:
                problem = f"{type(error).__name__}: {error}"
            if problem:
                self.bad(place, problem)

    def games(self, chapter) -> None:
        for kind, rounds in chapter.games.items():
            for number, spec in enumerate(rounds, 1):
                if kind == "bug":
                    continue
                place = f"{chapter.id} {kind} {number}"
                if number == 1 and not spec.get("rules") and kind not in ("errors", "memory"):
                    self.bad(place, "needs rules for the ready screen")
                for rule in spec.get("rules", []):
                    self.pair(place, rule)
                try:
                    getattr(self, f"game_{kind}")(place, chapter, spec)
                except Exception as error:
                    self.bad(place, f"{type(error).__name__}: {error}")

    def game_sorter(self, place, chapter, spec):
        kinds = {rules.Sorter.type_of(v) for v in spec["values"]}
        if kinds != set(rules.TYPES):
            self.bad(place, f"has only the types {kinds}")

    def game_weight(self, place, chapter, spec):
        for expression in spec["expressions"]:
            value = eval(expression)
            if not 0 < value <= 60 or value * 2 != int(value * 2):
                self.bad(place, f"{expression} = {value} cannot be loaded")
            if rules.steps(expression)[-1] != repr(value):
                self.bad(place, f"wrong steps for {expression}")

    def game_trace(self, place, chapter, spec):
        self.early(place, chapter, spec["code"])
        for step in rules.trace(spec["code"]):
            if step["name"] and step["value"] != "set()":
                ast.literal_eval(step["value"])
        if not 3 <= len(rules.trace(spec["code"])) <= 12:
            self.bad(place, f"has {len(rules.trace(spec['code']))} steps")

    def game_slice(self, place, chapter, spec):
        data = ast.literal_eval(spec["data"])
        for part in spec["slices"]:
            wanted = [data[i] for i in rules.Slices.wanted({"data": data, "slice": part})]
            real = eval(f"data[{part}]", {"data": data})
            if ":" in part and wanted != list(real) or ":" not in part and wanted != [real]:
                self.bad(place, f"{part} is wrong")

    def game_path(self, place, chapter, spec):
        for goal in spec["goals"]:
            self.pair(place, goal["target"])
            task = {"name": spec["name"], "value": ast.literal_eval(spec["data"])}
            rules.Paths.follow(task, goal["path"])

    def game_scope(self, place, chapter, spec):
        lines = spec["code"].split("\n")
        for line, name, answer in spec["asks"]:
            if not re.search(rf"\b{name}\b", lines[line - 1]) or answer not in rules.SCOPES:
                self.bad(place, f"line {line} does not contain {name}")

    def game_errors(self, place, chapter, spec):
        self.pair(place, spec["why"])
        line, *_ = judge.crash(spec["code"])
        self.early(place, chapter, rules.Errors.repaired(spec, line))

        def job():
            for number, fix in enumerate(spec["fixes"]):
                done = run(rules.Errors.repaired({**spec, "fixes": [fix]}, line))
                right = not done.returncode and done.stdout.strip() == spec["output"]
                if right != (number == 0):
                    return place, f"repair {fix!r} gives {done.stdout.strip()!r} {done.stderr[-80:]}"
            return None

        self.jobs.append(job)

    def game_stack(self, place, chapter, spec):
        if len(rules.calls(spec["code"], spec["call"], spec["function"])) < 4:
            self.bad(place, "is too short")

    def game_flow(self, place, chapter, spec):
        for node in spec["nodes"]:
            self.pair(place, node["text"])
        texts = [n["text"]["en"] for n in spec["nodes"] if not n.get("fixed")]
        if len(texts) != len(set(texts)):
            self.bad(place, "two blocks have the same text")
        for start, end, *_ in spec["edges"]:
            spec["nodes"][start], spec["nodes"][end]

    def game_lines(self, place, chapter, spec):
        self.early(place, chapter, spec["code"])
        self.jobs.append(
            lambda: (
                None
                if run(spec["code"]).stdout.strip() == spec["output"].strip()
                else (place, "the code does not print the wanted output")
            )
        )

    # --- the games of single buildings ----------------------------------------------------
    def game_memory(self, place, chapter, spec):
        for code, value in spec["pairs"]:
            result = value_of(code)
            if value not in (repr(result), result.__name__ if isinstance(result, type) else ""):
                self.bad(place, f"{code} is not {value}")

    def game_labels(self, place, chapter, spec):
        fine = [name for name in spec["names"] if not crafts.name_problem(name)]
        if not 0.3 < len(fine) / len(spec["names"]) < 0.7:
            self.bad(place, "needs about as many good names as bad ones")

    def game_lamp(self, place, chapter, spec):
        for condition in spec["conditions"]:
            self.early(place, chapter, condition)
            if not 2 <= len(crafts.Lamp.names(condition)) <= 4:
                self.bad(place, f"{condition} has too few or too many switches")
            crafts.Lamp.fewest(condition)

    def game_dial(self, place, chapter, spec):
        for text in spec["ranges"]:
            if not crafts.Dial.numbers(text) or len(crafts.Dial.numbers(text)) > 12:
                self.bad(place, f"{text} does not fit")

    def wheels(self, place, spec, game, wanted=True):
        for task in spec["tasks"]:
            words = [wheel[n] for wheel, n in zip(spec["wheels"], task["right"], strict=True)]
            whole = {**spec, **task, "answer": words}
            results = [game.result(whole, combo) for combo in itertools.product(*spec["wheels"])]
            if results.count(game.result(whole, words)) > 2 or hasattr(builtins, game.result(whole, words)):
                self.bad(place, f"{words}: too many positions are right")

    def game_disguise(self, place, chapter, spec):
        self.wheels(place, spec, crafts.Disguise([]))

    def game_pipe(self, place, chapter, spec):
        self.wheels(place, spec, crafts.Pipe([]))

    def game_relay(self, place, chapter, spec):
        self.wheels(place, spec, crafts.Relay([]))
        for task in spec["tasks"]:
            self.pair(place, task["ask"])
            self.pair(place, task["why"])

    def game_family(self, place, chapter, spec):
        self.early(place, chapter, spec["code"])
        if len({task["answer"] for task in crafts.family_tasks(spec)}) < 3:
            self.bad(place, "the answers are too much alike")

    def game_shelf(self, place, chapter, spec):
        folders = {path for _, name, path in crafts.Shelf.rows(spec["files"]) if name.endswith("/")}
        for at, goal in spec["ways"]:
            if at not in folders or goal not in spec["files"]:
                self.bad(place, f"{at} or {goal} does not exist")

    def game_tokens(self, place, chapter, spec):
        for line in spec["code"]:
            if not 2 <= len(crafts.Tokens.cuts(line)) <= 12 or len(line) > 20:
                self.bad(place, f"{line} is too short or too long")

    def game_tree(self, place, chapter, spec):
        for text in spec["expressions"]:
            if len(crafts.Tree.operations(text)) < 2:
                self.bad(place, f"{text} is too short")

    def game_paint(self, place, chapter, spec):
        ast.parse(spec["code"])
        if not 7 <= len(crafts.words(spec["code"])) <= 14:
            self.bad(place, f"has {len(crafts.words(spec['code']))} words")

    def game_wrap(self, place, chapter, spec):
        self.early(place, chapter, spec["code"])
        for order in spec["orders"]:
            results = [crafts.Wrap.output(spec, list(way)) for way in itertools.permutations(order)]
            if results.count(crafts.Wrap.output(spec, order)) > 2:
                self.bad(place, f"{order}: too many orders are right")

    def game_repair(self, place, chapter, spec):
        for toy in spec["toys"]:
            self.pair(place, toy["why"])

            def job(toy=toy):
                good, broken = (run(toy["code"].replace("@@", text)) for text in (toy["fix"], ""))
                if good.returncode or good.stdout.strip() != toy["wanted"]:
                    return place, f"the repaired toy prints {good.stdout!r} {good.stderr[-100:]}"
                if not broken.returncode and broken.stdout == good.stdout:
                    return place, "the toy is not broken"
                return None

            self.jobs.append(job)

    def game_sorting(self, place, chapter, spec):
        if not 3 <= len(crafts.swaps(spec["numbers"], spec["how"])) <= 9 or spec["how"] not in (
            *("selection", "bubble", "insertion"),
        ):
            self.bad(place, "needs three to nine swaps")

    def game_signal(self, place, chapter, spec):
        for track in spec["tracks"]:
            ast.parse(track["code"])
            self.pair(place, track["why"])
            if not 1 <= track["guard"][0] <= track["guard"][1] <= track["code"].count("\n") + 1:
                self.bad(place, "the guarded lines do not exist")

    def game_git(self, place, chapter, spec):
        for case in spec["cases"]:
            self.pair(place, case["ask"])
            self.pair(place, case["why"])
            if git.TimeMachine([case]).solved:
                self.bad(place, f"nothing to do: {case['ask']['en']}")

    def game_detective(self, place, chapter, spec):
        for clue in spec["clues"]:
            self.pair(place, clue["ask"])
            self.pair(place, clue["story"])
            if not crafts.Detective.query(spec["setup"], clue["solution"])[1]:
                self.bad(place, f"{clue['solution']} finds nothing")

    def game_lab(self, place, chapter, spec):
        if len(spec["spots"]) != len(spec["items"]) + 1:
            self.bad(place, "needs one spot more than items")
        self.game_machine(place, chapter, spec)

    def game_maze(self, place, chapter, spec):
        self.pair(place, spec["task"])

        def job():
            for code, good in (("solution", True), ("starter", False)):
                text = json.dumps({"code": spec[code], "items": spec["items"], "result": spec["result"]})
                done = subprocess.run(
                    command(sys.executable, HERE / "machine.py"),
                    input=text,
                    capture_output=True,
                    encoding="utf-8",
                    timeout=20,
                )
                ways = [
                    json.loads(x[len(MARK) :])["value"]
                    for x in done.stdout.splitlines()
                    if x.startswith(MARK)
                ]
                solved = len(ways) == len(spec["items"])
                for item, way in zip(spec["items"], ways, strict=False):
                    places, problem = island.walk(item["maze"], way)
                    if problem or spec.get("shortest") and len(places) - 1 > island.shortest(item["maze"]):
                        solved = False
                if solved != good:
                    return place, f"{code}: {ways} {done.stderr[-200:]}"
            return None

        self.jobs.append(job)

    def game_window(self, place, chapter, spec):
        self.pair(place, spec["title"])
        used = set()
        for number, widget in enumerate(spec["widgets"]):
            row, column, span = widget["at"]
            cells = {(row, column + i) for i in range(span)}
            if used & cells or row >= island.ROWS or column + span > island.COLUMNS:
                self.bad(place, f"{widget['name']} does not fit")
            used |= cells
            if number >= island.ROWS:
                self.bad(place, "has too many widgets")
        if all(widget["at"] == [number, 0, 1] for number, widget in enumerate(spec["widgets"])):
            self.bad(place, "there is nothing to do")

    def game_routes(self, place, chapter, spec):
        tasks = island.route_tasks(spec)
        ast.parse(tasks[0]["code"])
        if len({task["answer"] for task in tasks}) < 4 or len({task["ask"] for task in tasks}) < len(tasks):
            self.bad(place, "the answers are too similar")

    def game_tidy(self, place, chapter, spec):
        """The right option never changes what the program prints, a wrong one breaks it or has a note."""
        self.pair(place, spec["title"])
        wanted = judge.run(spec["code"], "prints")
        for task in island.tidy_tasks(spec):
            self.pair(place, task["why"])
            if len(set(task["options"])) != len(task["options"]) or task["code"].count(task["old"]) != 1:
                self.bad(place, f"unclear step: {task['old']!r}")
            for option in task["options"]:
                result = judge.run(task["code"].replace(task["old"], option, 1), "prints")
                note = task["notes"].get(option)
                if option == task["answer"]:
                    if result != wanted:
                        self.bad(place, f"{option!r} prints {result!r} instead of {wanted!r}")
                elif note:
                    self.pair(place, note)
                elif result == wanted:
                    self.bad(place, f"{option!r} works, so it needs a note")

    def game_machine(self, place, chapter, spec):
        self.pair(place, spec["task"])
        for code in ("starter", "solution"):
            self.early(place, chapter, spec[code])

        def job():
            for code, good in (("solution", True), ("starter", False)):
                text = json.dumps(
                    {"code": spec[code], "items": spec["items"], "result": spec.get("result", "")}
                )
                done = subprocess.run(
                    command(sys.executable, HERE / "machine.py"),
                    input=text,
                    capture_output=True,
                    encoding="utf-8",
                    timeout=20,
                )
                values = [
                    json.loads(x[len(MARK) :])["value"]
                    for x in done.stdout.splitlines()
                    if x.startswith(MARK)
                ]
                wanted = [[str(n) for n in spec["wanted"]]] if spec["kind"] == "lock" else spec["wanted"]
                if (values == wanted) != good:
                    return place, f"{code}: {values} instead of {wanted} {done.stderr[-200:]}"
            return None

        self.jobs.append(job)

    def game_trap(self, place, chapter, spec):
        self.pair(place, spec["task"])
        for copy in spec["copies"]:
            self.pair(place, copy["hint"])

        def job():
            versions = [spec["right"], *[c["code"] for c in spec["copies"]]]
            for code, good in (("solution", True), ("starter", False)):
                text = json.dumps({"tests": spec[code], "module": spec["module"], "versions": versions})
                done = subprocess.run(
                    command(sys.executable, HERE / "trap.py"),
                    input=text,
                    capture_output=True,
                    encoding="utf-8",
                    timeout=20,
                )
                found = [
                    json.loads(x[len(MARK) :])["failure"]
                    for x in done.stdout.splitlines()
                    if x.startswith(MARK)
                ]
                won = len(found) == len(versions) and found[0] is None and all(found[1:])
                if won != good:
                    return place, f"{code}: {found} {done.stderr[-200:]}"
            return None

        self.jobs.append(job)

    def project(self, chapter, project) -> None:
        place = f"{chapter.id}/{project.id}"
        self.pair(place, project.title)
        self.pair(place, project.task)
        for hint in project.hints:
            self.pair(place, hint)
        for name, text in {**project.starter, **project.solution}.items():
            if name.endswith(".py"):
                self.early(f"{place} {name}", chapter, text)
        if any(not has_package(sys.executable, name) for name in project.needs):
            print(f"NOT CHECKED {place}: needs {', '.join(project.needs)}")
            return

        def good():
            passed, extra, failures = project_results(project, {**project.starter, **project.solution})
            return None if passed and extra else (place, f"the solution fails: {failures}")

        def bad():
            return (
                (place, "the starter already passes")
                if project_results(project, project.starter)[0]
                else None
            )

        self.jobs += [good, bad]


def main() -> int:
    validator = Validator(sys.argv[1:])
    problems = validator.run_all()
    for problem in problems:
        print("PROBLEM", problem)
    chapters = validator.chapters
    kinds = ("lessons", "drills", "projects")
    lessons, questions, projects = (sum(len(getattr(c, kind)) for c in chapters) for kind in kinds)
    print(
        f"{len(chapters)} chapters, {lessons} lessons, {questions} questions, {projects} projects: "
        f"{len(problems)} problems"
    )
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
