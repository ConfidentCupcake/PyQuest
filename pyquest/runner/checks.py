"""Project files on disk, and running the checks of a project."""

import json
import shutil
import tempfile
from pathlib import Path

from pyquest import settings
from pyquest.runner.process import Process
from pyquest.runner.python import HERE, command

MARK = "@@PQ"


class Folder:
    """The player's files for one project. They are normal files that any editor can open."""

    def __init__(self, project, root: Path):
        self.project = project
        self.path = root / project.chapter / project.id
        self.path.mkdir(parents=True, exist_ok=True)
        for name, text in {**project.starter, **project.data}.items():
            if not (self.path / name).exists():
                self.write(name, text)

    def read(self, name: str) -> str:
        return (self.path / name).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")

    def write(self, name: str, text: str) -> None:
        with open(self.path / name, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)

    def stamp(self, name: str) -> float:
        """The time of the last change, to notice when another editor saved the file."""
        try:
            return (self.path / name).stat().st_mtime
        except OSError:
            return 0

    def names(self) -> list[str]:
        """The project's own files first, then files you added yourself."""
        extra = sorted(p.name for p in self.path.glob("*.py") if p.name not in self.project.starter)
        return list(self.project.starter) + extra


class Messages:
    """A helper process that reports JSON lines. Everything else it prints is kept as text."""

    def __init__(self, args, cwd, limit=settings.CHECK_LIMIT, text=None):
        self.process = Process(args, cwd, limit, text)
        self.rest, self.output, self.errors = "", "", ""

    def poll(self) -> list[dict]:
        done = not self.process.running
        for kind, text in self.process.poll():
            if kind == "err":
                self.errors += text
            else:
                self.rest += text
        found, lines = [], self.rest.split("\n")
        self.rest = "" if done else lines.pop()
        for line in lines:
            if line.startswith(MARK):
                found.append(json.loads(line[len(MARK) :]))
            elif line.strip():
                self.output += line + "\n"
        return found

    @property
    def running(self) -> bool:
        return self.process.running


class Check:
    """All tests of a project, running in the background. results fills up as they finish."""

    def __init__(self, project, folder: Path, python: str, limit=settings.CHECK_LIMIT):
        self.results, self.current, self.done = [], None, False
        self.work = Path(tempfile.mkdtemp(prefix="pyquest_"))
        tests = self.work / "tests.py"
        tests.write_text(project.tests, encoding="utf-8")
        self.messages = Messages(command(python, HERE / "pq.py", folder, tests), folder, limit, text="")

    def update(self) -> None:
        if self.done:
            return
        for message in self.messages.poll():
            if "start" in message:
                self.current = message
            elif "result" in message:
                self.results.append(message["result"])
                self.current = None
            else:
                self.finish()
                return
        if not self.messages.running and not self.messages.process.queue.qsize() and not self.messages.rest:
            name = self.current["start"] if self.current else {"en": "Start", "de": "Start"}
            en, de = "The check stopped unexpectedly.", "Die Prüfung wurde unerwartet beendet."
            if self.messages.process.timed_out:
                en = "This took too long and was stopped. Is there an endless loop?"
                de = "Das hat zu lange gedauert und wurde beendet. Gibt es eine Endlosschleife?"
            elif self.messages.errors.strip():
                en = de = self.messages.errors.strip().splitlines()[-1]
            self.results.append(
                {"name": name, "ok": False, "stretch": False, "message": {"en": en, "de": de}}
            )
            self.finish()

    def finish(self) -> None:
        self.done = True
        self.messages.process.stop()
        shutil.rmtree(self.work, ignore_errors=True)

    @property
    def passed(self) -> bool:
        required = [r for r in self.results if not r["stretch"]]
        return self.done and bool(required) and all(r["ok"] for r in required)

    @property
    def stretch(self) -> bool:
        extra = [r for r in self.results if r["stretch"]]
        return self.done and bool(extra) and all(r["ok"] for r in extra)
