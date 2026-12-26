"""Tests your own Firebase project:  python -m tools.check_online

It makes two accounts for a moment, tries what is allowed and what must be forbidden, and deletes
everything again. Run it after you have filled in online/config.json and published the rules.
"""

import secrets
import sys

from pyquest.firebase import CloudError, Firebase, load_config

HINTS = {
    "OFFLINE": "No connection to Firebase. Is the internet working?",
    "INVALID_ARGUMENT": "The apiKey in online/config.json is not right.",
    "API_KEY_INVALID": "The apiKey in online/config.json is not right.",
    "CONFIGURATION_NOT_FOUND": "Open Authentication in the console and press Get started.",
    "OPERATION_NOT_ALLOWED": "Switch on Email/Password under Authentication -> Sign-in method.",
    "NO_DATABASE": "Create a Firestore database in the console.",
    "PERMISSION_DENIED": "Publish the text of online/firestore.rules under Firestore Database -> Rules.",
}


def main(config: dict | None = None) -> int:
    config = config or load_config()
    if not config:
        print("Fill in apiKey and projectId in online/config.json first.")
        return 1
    firebase, sessions, bad = Firebase(config), [], 0
    word = secrets.token_hex(3)

    def profile(uid, name):
        return firebase.write(f"players/{uid}", {"name": name, "key": name.lower(), "scores": "{}"})

    def entry(uid, name, points, board="arcade:sorter"):
        data = {"name": name, "points": points, "info": {"right": 1}, "day": "2026-01-01"}
        return firebase.write(f"boards/{board}/entries/{uid}", data)

    def check(text, allowed, action):
        nonlocal bad
        try:
            action()
            done = True
        except CloudError as error:
            if error.code not in ("PERMISSION_DENIED", "ALREADY_EXISTS"):
                raise
            done = False
        bad += done != allowed
        print("ok     " if done == allowed else "WRONG  ", text)

    try:
        for number in range(2):
            email = f"pyquest-test-{word}-{number}@example.com"
            sessions.append(firebase.sign_up(email, secrets.token_urlsafe(16) + "aA1!"))
        print("ok      make an account")
        (a, b), one, two = sessions, f"T{word}a", f"T{word}b"
        for session, name in ((a, one), (b, two)):
            changes = [firebase.write(f"names/{name.lower()}", {"uid": session.uid, "name": name}, new=True)]
            changes.append(profile(session.uid, name))
            check(f"reserve the name {name}", True, lambda s=session, c=changes: firebase.commit(s, c))
        steal = firebase.write(f"names/{one.lower()}", {"uid": b.uid, "name": one})
        check("take the name of somebody else: forbidden", False, lambda: firebase.commit(b, [steal]))
        check("send a score", True, lambda: firebase.commit(a, [entry(a.uid, one, 500)]))
        check("improve a score", True, lambda: firebase.commit(a, [entry(a.uid, one, 600)]))
        check("make a score worse: forbidden", False, lambda: firebase.commit(a, [entry(a.uid, one, 100)]))
        check("an impossible score: forbidden", False, lambda: firebase.commit(a, [entry(a.uid, one, 9999)]))
        check("a wrong name: forbidden", False, lambda: firebase.commit(b, [entry(b.uid, one, 5)]))
        check(
            "write for somebody else: forbidden", False, lambda: firebase.commit(b, [entry(a.uid, one, 700)])
        )
        odd = entry(a.uid, one, 5, "something")
        check("a board that does not exist: forbidden", False, lambda: firebase.commit(a, [odd]))
        many = [entry(a.uid, one, 20 + n, f"typing:en:time:{t}") for n, t in enumerate((15, 30, 60, 120))]
        many += [entry(a.uid, one, 20 + n, f"typing:de:words:{t}") for n, t in enumerate((10, 25, 50, 100))]
        many += [
            entry(a.uid, one, 61.4, "typing:en+punctuation+numbers:words:25"),
            entry(a.uid, one, 5, "course:xp"),
        ]
        check("send ten scores together", True, lambda: firebase.commit(a, many))
        check("read a board", True, lambda: firebase.top(b, "boards/arcade:sorter/entries", "points", 10))
        check(
            "read the profile of somebody else: forbidden", False, lambda: firebase.get(b, f"players/{a.uid}")
        )
        gone = [firebase.remove(change["update"]["name"].partition("/documents/")[2]) for change in many]
        gone += [firebase.remove(f"boards/arcade:sorter/entries/{a.uid}")]
        check(
            "delete the scores", True, lambda: [firebase.commit(a, gone[:10]), firebase.commit(a, gone[10:])]
        )
        for session, name in ((a, one), (b, two)):
            gone = [firebase.remove(f"names/{name.lower()}"), firebase.remove(f"players/{session.uid}")]
            check(f"delete the profile {name}", True, lambda s=session, g=gone: firebase.commit(s, g))
    except CloudError as error:
        print(f"STOPPED by {error.code}. {HINTS.get(error.code, '')}")
        bad += 1
    finally:
        for session in sessions:
            try:
                firebase.delete_user(session)
            except CloudError as error:
                print(f"A test account is still there ({error.code}). Delete it in the console.")
    print("Everything works." if not bad else "Something is not right yet.")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
