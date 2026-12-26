"""The course: chapters, lessons, questions, games and projects, read from the content folder.

One chapter is one folder:
    chapter.toml            title, map, boss, scenery and the person who greets you
    lessons.md              all lessons, both languages, with shared code (see read_lessons)
    deeper.md               the other parts of every lesson (see read_deeper)
    drills.toml             questions for the shooter, the boss and the review arcade
    games.toml              rounds for the chapter's mini-games
    projects/<id>/          project.toml, starter/, solution/, tests.py and maybe show.py and data/
"""

import hashlib
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from pyquest import settings
from pyquest.games.crafts import Memory


@dataclass
class Code:
    text: str
    mode: str = "run"  # run, predict, show (cannot be run) or error (fails on purpose)
    inputs: list = field(default_factory=list)
    runs: list = field(default_factory=list)  # for exercises: the inputs of every run
    needs: list = field(default_factory=list)


@dataclass
class Turn:
    """A small exercise. The player's program has to print the same as the solution."""

    task: dict
    starter: str
    solution: str
    inputs: list  # the typed lines of every run
    needs: list  # words that have to be in the program


@dataclass
class Deeper:
    """What a lesson has besides its explanation."""

    why: dict
    lines: Code
    notes: dict  # language -> one text for every line of the program
    mistakes: list  # pages
    turn: Turn
    title: dict  # of the extra pages
    extra: list


@dataclass
class Lesson:
    id: str
    title: dict
    floor: int
    pages: list  # each page is a list of {"en":..., "de":...} texts and Code blocks
    deeper: Deeper | None = None


@dataclass
class Project:
    id: str
    chapter: str
    title: dict
    task: dict
    hints: list
    starter: dict  # file name -> text
    solution: dict
    data: dict = field(default_factory=dict)
    tests: str = ""
    show: str = ""  # the name of an animation that this project's code drives
    show_code: str = ""
    optional: bool = False
    needs: list = field(default_factory=list)
    kind: str = "project"  # or "bug", "plot" and "quest"
    start: str = ""  # the file that F5 runs, if it is not main.py
    quest: dict = field(default_factory=dict)  # for a quest: who asks for it, where, and after what

    @property
    def main(self) -> str:
        return self.start or "main.py" if "main.py" in self.starter else list(self.starter)[-1]


@dataclass
class Chapter:
    id: str
    order: int
    map: str
    title: dict
    icon: str
    backdrop: str
    boss: str
    npc: str
    greeting: dict
    rules: list
    after: str = ""
    calm: bool = False  # True: no time pressure in its games
    lessons: list = field(default_factory=list)
    drills: list = field(default_factory=list)
    games: dict = field(default_factory=dict)
    projects: list = field(default_factory=list)

    @property
    def number(self) -> str:
        letter, first = {"town": ("", 0), "harbour": ("H", 15), "island": ("I", 23)}[self.map]
        return f"{letter}{self.order - first}"


MASTER = 800  # points against the boss that a mastered building needs


def read_toml(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, "rb") as file:
        return tomllib.load(file)


def read_lessons(text: str) -> list[Lesson]:
    """Lessons in one Markdown-like file.

    "# id | English title | German title" starts a lesson; "| 2" at the end puts it on the upper floor.
    "---" starts a new page. "[en]" and "[de]" start a text in that language, on the same line or the next.
    A code block is shared by both languages: ```py run, ```py predict, ```py error or ```py show,
    if needed with input=Anna,30 for the lines that input() receives.
    """
    lessons, pages, language, code = [], [], None, None
    for line in text.replace("\r\n", "\n").split("\n"):
        if code is not None:
            if line.startswith("```"):
                code.text = code.text.rstrip("\n")
                code = None
            else:
                code.text += line + "\n"
        elif line.startswith("# "):
            parts = [part.strip() for part in line[2:].split("|")]
            pages = [[]]
            floor = int(parts[3]) if len(parts) > 3 else 1
            lessons.append(Lesson(parts[0], {"en": parts[1], "de": parts[2]}, floor, pages))
            language = None
        elif line.strip() == "---":
            pages.append([])
            language = None
        elif line.startswith("```"):
            words = line[3:].split()
            inputs = next((w[6:].split(",") for w in words if w.startswith("input=")), [])
            runs = [w[6:].replace("+", " ").split(",") for w in words if w.startswith("input=")]
            needs = next((w[6:].replace("+", " ").split(",") for w in words if w.startswith("needs=")), [])
            code = Code("", words[1] if len(words) > 1 else "run", inputs, runs, needs)
            pages[-1].append(code)
            language = None
        elif line.strip()[:4] in ("[en]", "[de]"):
            language = line.strip()[1:3]
            if language == "en" or not pages[-1] or not isinstance(pages[-1][-1], dict):
                pages[-1].append({})
            pages[-1][-1][language] = line.strip()[4:].strip() + "\n"
        elif language:
            pages[-1][-1][language] += line + "\n"
    for lesson in lessons:
        for page in lesson.pages:
            for block in page:
                if isinstance(block, dict):
                    for key in block:
                        block[key] = join_lines(block[key])
    return lessons


def sections(text: str, mark: str) -> list[tuple[str, str]]:
    """The headings that start with mark, and what follows them. Comments in code are no headings."""
    found, inside = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            inside = not inside
        if line.startswith(mark) and not inside:
            found.append((line.removeprefix(mark).strip(), []))
        elif found:
            found[-1][1].append(line)
    return [(head, "\n".join(body)) for head, body in found]


def read_deeper(text: str) -> dict[str, Deeper]:
    """The other parts of the lessons, by the id of the lesson.

    "# id" starts a lesson, and "## why", "## lines", "## mistakes", "## turn" and
    "## extra | English title | German title" start its parts. Inside a part, everything is written
    as in lessons.md. The text of "lines" is a list with one point for every line of the program that
    is not empty. "turn" has two code blocks, starter and solution. The solution can have
    needs=for,range (words that must be used) and input=3,4 for every run. There, + is a space.
    """
    found = {}
    for name, rest in sections(text.replace("\r\n", "\n"), "# "):
        parts, titles = {}, {}
        for head, body in sections(rest, "## "):
            kind, *title = [word.strip() for word in head.split("|")]
            titles[kind] = title
            parts[kind] = read_lessons(f"# x | x | x\n{body}")[0].pages
        (lines, notes), (task, starter, solution) = parts["lines"][0], parts["turn"][0]
        notes = {
            key: [n.strip() for n in value.split("- ", 1)[1].split("\n- ")] for key, value in notes.items()
        }
        turn = Turn(task, starter.text, solution.text, solution.runs, solution.needs)
        extra = dict(zip(("en", "de"), titles["extra"], strict=True))
        found[name] = Deeper(parts["why"][0][0], lines, notes, parts["mistakes"], turn, extra, parts["extra"])
    return found


def join_lines(text: str) -> str:
    """Lines of one paragraph belong together; an empty line or "- " starts something new."""
    text = re.sub(r"(?<!\n)\n(?!\n|- )", " ", text.strip())
    return re.sub(r"[ ]{2,}", " ", text)


def read_folder(folder: Path) -> dict:
    if not folder.is_dir():
        return {}
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(folder.iterdir()) if p.is_file()}


def read_project(folder: Path, chapter: str) -> Project:
    spec = read_toml(folder / "project.toml")
    starter = read_folder(folder / "starter")
    order = spec.get("files", list(starter))
    code = {
        name: (folder / name).read_text(encoding="utf-8") if (folder / name).exists() else ""
        for name in ("tests.py", "show.py")
    }
    return Project(
        folder.name,
        chapter,
        spec["title"],
        spec["task"],
        spec.get("hints", []),
        {name: starter[name] for name in order},
        read_folder(folder / "solution"),
        read_folder(folder / "data"),
        code["tests.py"],
        spec.get("show", ""),
        code["show.py"],
        spec.get("optional", False),
        spec.get("needs", []),
        start=spec.get("main", ""),
    )


def read_quest(folder: Path) -> Project:
    """A small program that somebody on a map asks for. It mixes the topics of several buildings."""
    quest = read_project(folder, "quests")
    spec = read_toml(folder / "project.toml")
    quest.kind = "quest"
    quest.quest = {key: spec[key] for key in ("map", "at", "person", "after", "ask")}
    return quest


def bug_project(chapter: str, number: int, spec: dict) -> Project:
    """A Bug Hunt is a small project: a broken program, and a check of what it prints."""
    tests = (
        'from pq import eq, run\n\n\ndef test_output():\n    "The program prints the right thing | '
        'Das Programm gibt das Richtige aus"\n'
        f'    eq(run({spec.get("inputs", [])!r}).out.strip(), {spec["expect"]!r}, "main.py")\n'
    )
    return Project(
        f"bug_{chapter}_{number}",
        chapter,
        spec["title"],
        spec["task"],
        [spec["hint"]],
        {"main.py": spec["code"]},
        {"main.py": spec["fixed"]},
        {},
        tests,
        kind="bug",
    )


def read_chapter(folder: Path) -> Chapter:
    spec = read_toml(folder / "chapter.toml")
    chapter = Chapter(
        spec["id"],
        spec["order"],
        spec["map"],
        spec["title"],
        spec["icon"],
        spec["backdrop"],
        spec["boss"],
        spec["npc"],
        spec["greeting"],
        spec["rules"],
        spec.get("after", ""),
    )
    lessons = folder / "lessons.md"
    chapter.lessons = read_lessons(lessons.read_text(encoding="utf-8")) if lessons.exists() else []
    deeper = folder / "deeper.md"
    more = read_deeper(deeper.read_text(encoding="utf-8")) if deeper.exists() else {}
    for lesson in chapter.lessons:
        lesson.deeper = more.get(lesson.id)
    for question in read_toml(folder / "drills.toml").get("q", []):
        source = question["kind"] + question.get("code", "") + question.get("ask", {}).get("en", "")
        question["id"] = f"{chapter.id}:{hashlib.sha1(source.encode()).hexdigest()[:8]}"
        chapter.drills.append(question)
    chapter.games = read_toml(folder / "games.toml")
    pairs = [pair for spec in chapter.games.get("memory", []) for pair in spec["pairs"]]
    pairs += Memory.pairs_of(chapter.drills)
    chapter.games["memory"] = [{"pairs": pairs}] if len(Memory(pairs, None).pairs) == Memory.PAIRS else []
    chapter.games["bug"] = [
        bug_project(chapter.id, number, bug) for number, bug in enumerate(chapter.games.get("bug", []), 1)
    ]
    chapter.games = {kind: rounds for kind, rounds in chapter.games.items() if rounds}
    if (folder / "projects").is_dir():
        projects = [read_project(p, chapter.id) for p in (folder / "projects").iterdir() if p.is_dir()]
        order = spec.get("projects", [])
        chapter.projects = sorted(projects, key=lambda p: order.index(p.id) if p.id in order else 99)
    return chapter


class Course:
    """Every chapter in order, and the rules about what is open and finished."""

    def __init__(self, folder: Path = settings.CONTENT_DIR):
        chapters = [read_chapter(p) for p in (folder / "chapters").iterdir() if (p / "chapter.toml").exists()]
        self.chapters = sorted(chapters, key=lambda chapter: chapter.order)
        self.by_id = {chapter.id: chapter for chapter in self.chapters}
        self.questions = {q["id"]: q for chapter in self.chapters for q in chapter.drills}
        quests = [read_quest(p) for p in (folder / "quests").iterdir() if (p / "project.toml").exists()]
        self.quests = sorted(quests, key=self.last_topic)
        self.ideas = read_toml(folder / "plot.toml").get("idea", [])

    @property
    def sides(self) -> list[list[Chapter]]:
        """All chapters in two columns: the Town, and what lies behind the sea."""
        return [self.on_map("town"), [c for name in settings.MAPS[1:] for c in self.on_map(name)]]

    def on_map(self, name: str) -> list[Chapter]:
        return [chapter for chapter in self.chapters if chapter.map == name]

    def before(self, chapter: Chapter) -> Chapter | None:
        """The chapter that has to be finished first. Harbour buildings have none."""
        if chapter.map != "town" or chapter.order == 1:
            return None
        return self.chapters[chapter.order - 2]

    def last_topic(self, quest: Project) -> int:
        return max(self.by_id[name].order for name in quest.quest["after"])

    # --- progress ---------------------------------------------------------
    def quests_on(self, map_name: str, save) -> list[Project]:
        """The quests that a player can solve, because everything they need was taught already."""
        free = save.options["free_play"]
        return [
            q
            for q in self.quests
            if q.quest["map"] == map_name
            and (free or all(self.finished(self.by_id[name], save) for name in q.quest["after"]))
        ]

    def stage(self, chapter, save) -> str:
        """How far a building is: closed, open, finished or mastered."""
        if not self.finished(chapter, save):
            return "open" if self.is_open(chapter, save) else "closed"
        games = [f"{chapter.id}/{kind}" for kind in ("drill", *chapter.games) if kind != "bug"]
        games += [bug.id for bug in chapter.games.get("bug", [])]
        everything = all(name in save["practice"] for name in games)
        return "mastered" if everything and save.best(f"{chapter.id}/boss") >= MASTER else "finished"

    def lessons_done(self, chapter, save) -> bool:
        return all(f"{chapter.id}/{lesson.id}" in save["lessons"] for lesson in chapter.lessons)

    def projects_done(self, chapter, save) -> bool:
        return all(p.id in save["projects"] for p in chapter.projects if not p.optional)

    def finished(self, chapter, save) -> bool:
        return (
            self.lessons_done(chapter, save)
            and self.projects_done(chapter, save)
            and chapter.id in save["bosses"]
        )

    def is_open(self, chapter, save) -> bool:
        before = self.before(chapter)
        return (
            before is None
            or save.options["free_play"]
            or chapter.id in save["opened"]
            or self.finished(before, save)
        )

    def map_open(self, name: str, save) -> bool:
        """The ferry to a map goes after the last building of the map before it."""
        if name == "town" or save.options["free_play"]:
            return True
        before = settings.MAPS[settings.MAPS.index(name) - 1]
        return self.finished(self.on_map(before)[-1], save)

    def can_enter(self, chapter, save) -> bool:
        """Is the building open, and is there a ferry to its map?"""
        return self.is_open(chapter, save) and self.map_open(chapter.map, save)

    def share_done(self, map_name: str, save) -> float:
        chapters = self.on_map(map_name)
        return sum(self.finished(c, save) for c in chapters) / max(1, len(chapters))
