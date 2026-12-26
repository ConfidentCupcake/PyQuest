"""Accounts and online high scores, without any drawing.

The game never waits for the internet: a second thread does the work, one job after the other, and
update() hands the results back. Scores are always saved on this computer first. When there is no
connection they are sent later.

In the database, names/ makes sure that a player name exists only once, players/ holds the best rounds
of an account (only its owner can read them), and boards/ holds the lists that everybody sees.
"""

import json
import queue
import re
import threading
import time

from pyquest import scores
from pyquest.firebase import CloudError, Firebase, Session

NAME = re.compile(r"[A-Za-z0-9À-ÖØ-öø-ÿ][A-Za-z0-9À-ÖØ-öø-ÿ _.-]{1,11}")
PASSWORD = 8  # characters at least
SHOWN = 10  # places of an online board
FRESH = 120  # so many seconds a board is shown before it is loaded again
PAUSE = 15  # seconds between two looks for new scores
SIGNED_OUT = {"TOKEN_EXPIRED", "INVALID_REFRESH_TOKEN", "USER_NOT_FOUND", "USER_DISABLED", "INVALID_ID_TOKEN"}


def is_public(board: str) -> bool:
    """The boards that everybody sees. A single drill or boss only counts inside its building's board."""
    return board.split("/")[0] in ("typing", "arcade", "chapter", "course", "daily", "golf")


def best_rounds(course, data: dict, today: str) -> dict[str, list]:
    """Everything an account has reached: board -> [points, details, day]."""
    found = {
        board: rounds[0]
        for board, rounds in data["scores"].items()
        if rounds and (not board.startswith("daily/") or board.split("/")[1] == today)  # not all old days
    }
    rows = {f"chapter/{c.id}": scores.chapter_row([c], "", True, data) for c in course.chapters}
    rows["course/points"] = scores.chapter_row(course.chapters, "", True, data)
    for row in scores.xp_rows([("", True, data)]):
        rows["course/xp"] = row
    return found | {board: [row.points, row.info, today] for board, row in rows.items() if row.points}


class Account:
    """The account of one player on this computer. The password is never stored."""

    EMPTY = {"uid": "", "email": "", "refresh": "", "shown": "", "sent": {}}

    def __init__(self, path=None):
        self.path, self.data = path, {**self.EMPTY, "sent": {}}
        if path is not None and path.exists():
            try:
                stored = json.loads(path.read_text(encoding="utf-8"))
                self.data.update({key: stored[key] for key in self.EMPTY if key in stored})
            except (OSError, ValueError, TypeError):
                pass  # damaged: the player has to log in again, nothing else is lost

    def __getitem__(self, key):
        return self.data[key]

    def update(self, **values) -> None:
        self.data.update(values)
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            spare = self.path.with_suffix(".tmp")
            spare.write_text(json.dumps(self.data), encoding="utf-8")
            spare.replace(self.path)

    def forget(self) -> None:
        self.update(uid="", email="", refresh="", shown="", sent={})


class Cloud:
    def __init__(self, app, config: dict):
        self.app, self.firebase = app, Firebase(config) if config else None
        self.sessions = {}  # uid -> Session
        self.pending = None  # (email, Session) of a new account that has no player name yet
        self.offline = False  # the player chose to play without the internet, until the next start
        self.boards = {}  # board -> (time, rows, error); rows is None while it is loading
        self.refused = {}  # what the database did not accept; it is not sent again and again
        self.wait, self.pause = 0.0, PAUSE
        self.syncing = False
        self.jobs, self.results, self.open = queue.Queue(), queue.Queue(), 0
        self.thread = None

    # --- the second thread ---------------------------------------------------------
    def run(self, work, then) -> None:
        """Do work() in the background. Later then(result, error code) is called by update()."""
        self.open += 1
        self.jobs.put((work, then))
        if self.thread is None:
            self.thread = threading.Thread(target=self.loop, daemon=True)
            self.thread.start()

    def loop(self) -> None:
        while True:
            work, then = self.jobs.get()
            try:
                self.results.put((then, work(), ""))
            except CloudError as error:
                self.results.put((then, None, error.code))
            except Exception as error:  # a strange answer must not end the thread
                self.results.put((then, None, type(error).__name__))

    def update(self, dt: float) -> None:
        while not self.results.empty():
            then, result, error = self.results.get()
            self.open -= 1
            then(result, error)
        if self.signed_in:
            session = self.sessions.get(self.account["uid"])
            if session and session.refresh != self.account["refresh"]:
                self.account.update(refresh=session.refresh)
            self.wait -= dt
            if self.wait <= 0:
                self.wait = self.pause
                self.sync()

    def finish(self, seconds: float = 4.0) -> None:
        """At the end of the game: send what is new, but never keep the player waiting for long."""
        if self.signed_in:
            self.sync()
            end = time.monotonic() + seconds
            while self.open and time.monotonic() < end:
                self.update(0)
                time.sleep(0.02)

    # --- who is signed in ------------------------------------------------------------
    @property
    def enabled(self) -> bool:
        return self.firebase is not None

    @property
    def account(self) -> Account:
        return self.app.account

    @property
    def signed_in(self) -> bool:
        return self.enabled and bool(self.account["uid"] and self.account["refresh"])

    @property
    def needs_account(self) -> bool:
        return self.enabled and not self.signed_in and not self.offline

    def session(self) -> Session:
        uid = self.account["uid"]
        return self.sessions.setdefault(uid, Session(uid, self.account["refresh"]))

    def register(self, email: str, password: str, name: str, fresh: bool, then) -> None:
        """Make an account, then reserve the name. then(error) is called at the end."""

        def work():
            self.pending = (email, self.firebase.sign_up(email, password))
            return self.claim(self.pending[1], name)

        self.run(work, lambda profile, error: self.entered(profile, error, fresh, then))

    def login(self, email: str, password: str, fresh: bool, then) -> None:
        def work():
            session = self.firebase.sign_in(email, password)
            self.pending = (email, session)
            profile = self.firebase.get(session, f"players/{session.uid}")
            if profile is None:
                raise CloudError("NAME_MISSING")
            return profile

        self.run(work, lambda profile, error: self.entered(profile, error, fresh, then))

    def choose_name(self, name: str, fresh: bool, then) -> None:
        """For an account that exists, but whose first name was already taken."""
        session = self.pending[1]
        self.run(
            lambda: self.claim(session, name),
            lambda profile, error: self.entered(profile, error, fresh, then),
        )

    def claim(self, session: Session, name: str, old: dict | None = None) -> dict:
        """Reserve a player name and write it into the profile. Runs in the second thread."""
        firebase, key = self.firebase, name.lower()
        owner = firebase.get(session, f"names/{key}")
        if owner and owner["uid"] != session.uid:
            raise CloudError("NAME_TAKEN")
        profile = {"name": name, "key": key, "scores": old["scores"] if old else "{}"}
        changes = [
            firebase.write(f"names/{key}", {"uid": session.uid, "name": name}, new=owner is None),
            firebase.write(f"players/{session.uid}", profile),
        ]
        if old and old["key"] != key:
            changes.append(firebase.remove(f"names/{old['key']}"))
        try:
            firebase.commit(session, changes)
        except CloudError as error:  # somebody was faster by a moment
            raise CloudError("NAME_TAKEN" if error.code == "ALREADY_EXISTS" else error.code) from None
        return profile

    def entered(self, profile: dict | None, error: str, fresh: bool, then) -> None:
        """Connect the account with a player on this computer.

        An account that was here before gets its own player back. A new one takes over the progress of
        the present player if that player has no account yet; otherwise it gets a new player.
        """
        if error:
            then(error)
            return
        app, (email, session) = self.app, self.pending
        self.pending = None
        self.sessions[session.uid] = session
        accounts = {p: app.players.account(p) for p in app.players.ids()} | {app.player: self.account}
        known = next((p for p, account in accounts.items() if account["uid"] == session.uid), None)
        if known is None and (fresh or self.account["uid"]):
            known = app.players.add(profile["name"], app.save.options)
        if known not in (None, app.player):
            app.switch_player(known)
        rounds = json.loads(profile["scores"])
        same = self.account["shown"] if self.account["uid"] else profile["name"]
        sent = {board: entry[0] for board, entry in rounds.items()}
        self.account.update(uid=session.uid, email=email, refresh=session.refresh, shown=same, sent=sent)
        for board, entry in rounds.items():
            if board.split("/")[0] not in ("chapter", "course"):  # these are worked out from the others
                app.save.merge(board, entry)
        app.save["name"] = profile["name"]
        app.save.write()
        self.boards.clear()
        self.offline, self.wait = False, 0.0
        then("")

    def sign_out(self) -> None:
        """The scores stay here, and the player stays connected with the account."""
        self.sessions.pop(self.account["uid"], None)
        self.account.update(refresh="")
        self.boards.clear()

    def send_password_mail(self, email: str, then) -> None:
        language = self.app.texts.language
        self.run(lambda: self.firebase.reset_password(email, language), lambda _, error: then(error))

    def rename(self, name: str, then) -> None:
        session, account = self.session(), self.account

        def work():
            profile = self.firebase.get(session, f"players/{session.uid}")
            if profile is None:
                raise CloudError("NAME_MISSING")
            return self.claim(session, name, profile)

        def done(profile, error):
            if not error and account is self.account:
                self.app.save["name"] = name
                self.app.save.write()
                self.wait = 0.0  # the boards get the new name at once
            then(error)

        self.run(work, done)

    def delete(self, password: str, then) -> None:
        """Remove everything that is online. The progress on this computer stays."""
        firebase, account, email = self.firebase, self.account, self.account["email"]

        def work():
            session = firebase.sign_in(email, password)
            if session.uid != account["uid"]:
                raise CloudError("INVALID_LOGIN_CREDENTIALS")
            profile = firebase.get(session, f"players/{session.uid}")
            if profile:
                boards = [board for board in json.loads(profile["scores"]) if is_public(board)]
                changes = [firebase.remove(self.place(board, session.uid)) for board in boards]
                changes += [
                    firebase.remove(f"names/{profile['key']}"),
                    firebase.remove(f"players/{session.uid}"),
                ]
                for start in range(0, len(changes), 10):
                    firebase.commit(session, changes[start : start + 10])
            firebase.delete_user(session)

        def done(_, error):
            if not error:
                self.sessions.pop(account["uid"], None)
                account.forget()
                self.boards.clear()
            then(error)

        self.run(work, done)

    # --- scores -------------------------------------------------------------------------
    @staticmethod
    def place(board: str, uid: str) -> str:
        return f"boards/{board.replace('/', ':')}/entries/{uid}"

    def news(self) -> dict[str, list]:
        """The rounds that are better than what the account has online."""
        app, sent = self.app, self.account["sent"]
        rounds = best_rounds(app.course, app.save.data, app.save.today())
        return {
            board: entry
            for board, entry in rounds.items()
            if entry[0] > max(sent.get(board, 0), self.refused.get((self.account["uid"], board), 0))
        }

    def sync(self) -> None:
        """Send new scores, if there are any."""
        news, account = self.news(), self.account
        if self.syncing or not (news or account["shown"] != self.app.save["name"]):
            return
        self.syncing, session = True, self.session()
        look = self.app.hero
        self.run(
            lambda: self.send(session, account["shown"], news, look), lambda *a: self.synced(account, *a)
        )

    def send(self, session: Session, shown: str, news: dict, look: str = "") -> tuple[dict, str]:
        """Runs in the second thread. Returns all rounds of the account and its name."""
        firebase = self.firebase
        profile = firebase.get(session, f"players/{session.uid}")
        if profile is None:
            raise CloudError("NAME_MISSING")
        name, online = profile["name"], json.loads(profile["scores"])
        better = {b: entry for b, entry in news.items() if entry[0] > online.get(b, [0])[0]}
        online |= better
        lines = [board for board in (online if shown != name else better) if is_public(board)]

        def change(board):
            points, info, day = online[board]
            data = {"name": name, "points": points, "info": {**info, "look": look}, "day": day}
            return firebase.write(self.place(board, session.uid), data)

        for start in range(0, len(lines), 10):
            part = lines[start : start + 10]
            try:
                firebase.commit(session, [change(board) for board in part])
            except CloudError as error:
                if error.code != "PERMISSION_DENIED":
                    raise
                for board in part:  # find the one that the rules do not accept
                    try:
                        firebase.commit(session, [change(board)])
                    except CloudError as error:
                        if error.code != "PERMISSION_DENIED":
                            raise
                        self.refused[session.uid, board] = online.pop(board)[0]
        if better:
            text = json.dumps(online, separators=(",", ":"))
            firebase.commit(session, [firebase.write(f"players/{session.uid}", {**profile, "scores": text})])
        return online, name

    def synced(self, account: Account, result, error: str) -> None:
        self.syncing = False
        self.pause = min(300, self.pause * 2) if error else PAUSE  # ask less often while it does not work
        self.wait = self.pause
        if error in SIGNED_OUT or error == "NAME_MISSING":
            account.update(refresh="")
            self.sessions.pop(account["uid"], None)
        if error:
            return
        rounds, name = result
        account.update(sent={board: entry[0] for board, entry in rounds.items()}, shown=name)
        if account is self.account:
            self.app.save["name"] = name
        self.boards.clear()  # load the lists again, now with the new scores

    def rows(self, board: str) -> tuple[list[scores.Row] | None, str]:
        """An online board as (rows, error). The rows are None until the answer has come."""
        when, found, error = self.boards.get(board, (0.0, None, ""))
        if board not in self.boards or time.monotonic() - when > (15 if error else FRESH):
            session, uid = self.session(), self.account["uid"]
            self.boards[board] = (time.monotonic(), found, "")
            path = self.place(board, "").removesuffix("/")

            def work():
                return [
                    scores.Row(
                        data["name"],
                        owner == uid,
                        data["points"],
                        data["info"],
                        data["day"],
                        str(data["info"].pop("look", "")),
                    )
                    for owner, data in self.firebase.top(session, path, "points", SHOWN)
                ]

            def done(rows, error):
                self.boards[board] = (time.monotonic(), rows if not error else found, error)

            self.run(work, done)
        return self.boards[board][1:]
