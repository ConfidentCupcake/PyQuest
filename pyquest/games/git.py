"""A very small git for the Time Machine of the town hall. It never touches a real file."""

import shlex

from pyquest.games.rules import Tasks

FREE = ("status", "log", "diff", "show")  # commands that only look


class GitError(Exception):
    """The command is not possible. The text is what git would say, but shorter."""


class Repo:
    """Commits, branches, the staging area and the working folder, all in memory."""

    def __init__(self):
        self.commits = {}  # id -> (parents, files, message)
        self.branches, self.branch = {"main": None}, "main"
        self.index, self.work = {}, {}

    # --- looking ------------------------------------------------------------------
    @property
    def head(self) -> str | None:
        return self.branches[self.branch]

    def files(self, commit: str | None) -> dict:
        return dict(self.commits[commit][1]) if commit else {}

    @property
    def state(self) -> tuple:
        """What counts when two repositories are compared. The ids and messages do not matter."""
        tips = {name: tuple(sorted(self.files(tip).items())) for name, tip in self.branches.items()}
        return tips, self.branch, self.index, self.work

    def find(self, name: str) -> str:
        """A commit by its id, by HEAD, HEAD~1 or by a branch."""
        base, _, back = name.partition("~")
        if name in self.commits:
            return name
        commit = self.head if base == "HEAD" else self.branches.get(base)
        for _ in range(int(back or 1) if "~" in name else 0):
            commit = self.commits[commit][0][0] if commit and self.commits[commit][0] else None
        if commit is None:
            raise GitError(f"unknown revision '{name}'")
        return commit

    def history(self) -> list[tuple[str, str]]:
        """The commits of this branch, the newest first, as (id, message)."""
        found, commit = [], self.head
        while commit:
            parents, _, message = self.commits[commit]
            found.append((commit, message))
            commit = parents[0] if parents else None
        return found

    def status(self) -> list[str]:
        saved, lines = self.files(self.head), [f"On branch {self.branch}"]
        for name in sorted({*saved, *self.index, *self.work}):
            if saved.get(name) != self.index.get(name):
                lines.append(f"staged:    {name}")
            if name in self.index and self.index[name] != self.work.get(name):
                lines.append(f"{'modified' if name in self.work else 'deleted'}:  {name}")
            if name in self.work and name not in self.index:
                lines.append(f"untracked: {name}")
        return lines if len(lines) > 1 else [*lines, "nothing to commit, working tree clean"]

    @property
    def dirty(self) -> bool:
        return self.files(self.head) != self.index or any(
            self.work.get(name) != text for name, text in self.index.items()
        )

    # --- changing -----------------------------------------------------------------
    def save(self, parents: list, files: dict, message: str) -> str:
        name = f"{(len(self.commits) + 1) * 2654435 % 0xFFFF:04x}"  # looks like the short id of a commit
        self.commits[name] = (parents, dict(files), message)
        self.branches[self.branch] = name
        return name

    def go_to(self, files: dict) -> None:
        """The folder and the staging area get these files. Untracked files stay."""
        loose = {name: text for name, text in self.work.items() if name not in self.index}
        self.index, self.work = dict(files), {**loose, **files}

    def run(self, line: str) -> str:
        """One command. Returns what git prints, or raises GitError."""
        try:
            words = shlex.split(line)
        except ValueError:
            raise GitError("a quote is not closed") from None
        if words[:1] == ["edit"]:  # only for the setup: edit file text
            self.work[words[1]] = words[2]
            return ""
        if words[:1] == ["delete"]:
            self.work.pop(words[1])
            return ""
        if words[:1] != ["git"] or len(words) < 2:
            raise GitError("every command begins with git")
        command = getattr(self, f"do_{words[1].replace('-', '_')}", None)
        if command is None:
            raise GitError(f"'{words[1]}' is not a git command of this machine")
        return command(words[2:])

    def do_status(self, words):
        return "\n".join(self.status())

    def do_log(self, words):
        return "\n".join(f"{name} {message}" for name, message in self.history()) or "no commits yet"

    def do_diff(self, words):
        old = self.files(self.head) if "--staged" in words else self.index
        new = self.index if "--staged" in words else {n: self.work.get(n, "") for n in self.index}
        return "\n".join(f"{n}: -{old.get(n, '')} +{t}" for n, t in new.items() if old.get(n) != t) or ""

    def do_show(self, words):
        _, files, message = self.commits[self.find(words[0] if words else "HEAD")]
        return "\n".join([message, *(f"{name}: {text}" for name, text in files.items())])

    def names(self, words: list) -> list[str]:
        if not words:
            raise GitError("which file?")
        known = {*self.work, *self.index, *self.files(self.head)}
        found = sorted(known) if "." in words or "-A" in words or "--all" in words else words
        for name in found:
            if name not in known:
                raise GitError(f"pathspec '{name}' did not match any files")
        return found

    def do_add(self, words):
        for name in self.names(words):
            if name in self.work:
                self.index[name] = self.work[name]
            else:
                self.index.pop(name, None)
        return ""

    def do_commit(self, words):
        if words[:1] in (["-am"], ["-a"]):
            for name in list(self.index):
                if name in self.work:
                    self.index[name] = self.work[name]
                else:
                    del self.index[name]
            words = ["-m", *words[1:]] if words[0] == "-am" else words[1:]
        if words[:1] != ["-m"] or len(words) != 2 or not words[1].strip():
            raise GitError('a commit needs a message: -m "..."')
        if self.index == self.files(self.head):
            raise GitError("nothing added to commit")
        name = self.save([self.head] if self.head else [], self.index, words[1])
        return f"[{self.branch} {name}] {words[1]}"

    def do_restore(self, words):
        source = next((w.split("=")[1] for w in words if w.startswith("--source=")), None)
        staged, files = "--staged" in words, [w for w in words if not w.startswith("--")]
        old = self.files(self.find(source)) if source else self.files(self.head) if staged else self.index
        for name in self.names(files):
            if staged:
                if name in old:
                    self.index[name] = old[name]
                else:
                    self.index.pop(name, None)
            elif name in old:
                self.work[name] = old[name]
            else:
                raise GitError(f"pathspec '{name}' did not match any files known to git")
        return ""

    def do_revert(self, words):
        words = [w for w in words if w != "--no-edit"]
        if not words:
            raise GitError("which commit?")
        if self.dirty:
            raise GitError("your local changes would be overwritten")
        name = self.find(words[0])
        parents, files, message = self.commits[name]
        before, now = self.files(parents[0] if parents else None), self.files(self.head)
        for file in {*before, *files}:
            if before.get(file) != files.get(file):
                if now.get(file) != files.get(file):
                    raise GitError(f"conflict in {file}")
                now.pop(file, None)
                if file in before:
                    now[file] = before[file]
        self.save([self.head], now, f'Revert "{message}"')
        self.go_to(now)
        return f'Revert "{message}"'

    def do_reset(self, words):
        how = next((w for w in words if w in ("--hard", "--soft", "--mixed")), "--mixed")
        rest = [w for w in words if not w.startswith("--")]
        if rest and rest[0] not in self.commits and rest[0].split("~")[0] not in ("HEAD", *self.branches):
            return self.do_restore(["--staged", *rest])
        name = self.find(rest[0] if rest else "HEAD")
        if how == "--hard":
            self.go_to(self.files(name))
        elif how == "--mixed":
            self.index = self.files(name)
        self.branches[self.branch] = name
        return f"HEAD is now at {name} {self.commits[name][2]}"

    def do_branch(self, words):
        if not words:
            return "\n".join(("* " if n == self.branch else "  ") + n for n in self.branches)
        if words[0] in ("-d", "-D"):
            if len(words) < 2 or words[1] == self.branch or words[1] not in self.branches:
                raise GitError("this branch cannot be deleted")
            del self.branches[words[1]]
        elif words[0] in self.branches:
            raise GitError(f"a branch named '{words[0]}' already exists")
        else:
            self.branches[words[0]] = self.head
        return ""

    def do_switch(self, words):
        if words[:1] in (["-c"], ["-b"]):
            self.do_branch(words[1:] or ["main"])
            words = words[1:]
        if not words or words[0] not in self.branches:
            raise GitError(f"invalid reference: {words[0] if words else ''}")
        if self.dirty and self.branches[words[0]] != self.head:
            raise GitError("your local changes would be overwritten")
        moved = self.branches[words[0]] != self.head
        self.branch = words[0]
        if moved:
            self.go_to(self.files(self.head))
        return f"Switched to branch '{self.branch}'"

    def do_checkout(self, words):
        if "--" in words:
            return self.do_restore(words[words.index("--") + 1 :])
        return self.do_switch(words)

    def do_merge(self, words):
        other = self.find(words[0]) if words else None
        if other is None:
            raise GitError("merge which branch?")
        if self.dirty:
            raise GitError("your local changes would be overwritten")
        mine, theirs = [name for name, _ in self.history()], []
        while other and other not in mine:
            theirs.append(other)
            parents = self.commits[other][0]
            other = parents[0] if parents else None
        if not theirs:
            return "Already up to date."
        base, new = self.files(other), self.files(theirs[0])
        if other == self.head:
            self.branches[self.branch] = theirs[0]
            self.go_to(new)
            return "Fast-forward"
        now = self.files(self.head)
        for file in {*base, *new, *now}:
            changed, mine_too = new.get(file) != base.get(file), now.get(file) != base.get(file)
            if changed and mine_too and new.get(file) != now.get(file):
                raise GitError(f"conflict in {file}")
            if changed:
                now.pop(file, None)
                if file in new:
                    now[file] = new[file]
        self.save([self.head, theirs[0]], now, f"Merge branch '{words[0]}'")
        self.go_to(now)
        return f"Merge branch '{words[0]}'"


class TimeMachine(Tasks):
    """Tasks with setup, ask and solution. It is solved as soon as the repository looks as it should."""

    def __init__(self, tasks: list[dict]):
        super().__init__(tasks)
        self.start()

    @staticmethod
    def after(lines: list[str]) -> Repo:
        repo = Repo()
        for line in lines:
            repo.run(line)
        return repo

    def start(self) -> None:
        if not self.over:
            self.repo = self.after(self.task["setup"])
            self.goal = self.after([*self.task["setup"], *self.task["solution"]]).state
            self.left = len(self.task["solution"]) + 2  # commands that change something

    def run(self, line: str) -> str:
        """Run one command; it costs a try unless it only looks."""
        words = line.split()
        if len(words) < 2 or words[1] not in FREE:
            self.left -= 1
        return self.repo.run(line)

    @property
    def solved(self) -> bool:
        return self.repo.state == self.goal

    def check(self, task, answer):
        return self.solved

    def next(self) -> None:
        super().next()
        self.start()
