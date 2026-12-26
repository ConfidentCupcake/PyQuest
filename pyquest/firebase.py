"""Talks to Firebase over the web: accounts (Authentication) and data (Cloud Firestore).

Only Python's own library is used. Every method waits for the answer, so the game calls them from a
second thread (see cloud.py). Everything that goes wrong becomes a CloudError with a short code.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from pyquest import settings

CONFIG = settings.BASE_DIR / "online" / "config.json"
TIMEOUT = 10  # seconds


class CloudError(Exception):
    """code is OFFLINE, or the first word of Firebase's own message, such as EMAIL_EXISTS."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass
class Session:
    """Who is signed in. The token is valid for an hour; with refresh a new one can be fetched."""

    uid: str
    refresh: str
    token: str = ""
    expires: float = 0.0


def load_config(path=CONFIG) -> dict:
    """The settings of your Firebase project. Without them the game stays on this computer."""
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
        return config if config["apiKey"] and config["projectId"] else {}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


# --- Firestore writes down the type of every value ---------------------------------------
def pack(value) -> dict:
    if isinstance(value, bool):
        return {"booleanValue": value}
    if isinstance(value, int):
        return {"integerValue": str(value)}
    if isinstance(value, float):
        return {"doubleValue": value}
    if isinstance(value, dict):
        return {"mapValue": {"fields": {key: pack(item) for key, item in value.items()}}}
    return {"stringValue": str(value)}


def unpack(value: dict):
    kind, content = next(iter(value.items()))
    if kind == "integerValue":
        return int(content)
    if kind == "mapValue":
        return {key: unpack(item) for key, item in content.get("fields", {}).items()}
    return content


class Firebase:
    def __init__(self, config: dict):
        self.key, self.project = config["apiKey"], config["projectId"]
        # The three addresses can be changed, so that tests can use a server on this computer.
        self.auth = config.get("authUrl", "https://identitytoolkit.googleapis.com/v1")
        self.tokens = config.get("tokenUrl", "https://securetoken.googleapis.com/v1")
        self.store = config.get("storeUrl", "https://firestore.googleapis.com/v1")
        self.root = f"projects/{self.project}/databases/(default)/documents"

    def call(self, url: str, body=None, token: str = "", form: bool = False, language: str = ""):
        headers, data = {}, None
        if form:
            data = urllib.parse.urlencode(body).encode()
        elif body is not None:
            data, headers["Content-Type"] = json.dumps(body).encode(), "application/json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if language:
            headers["X-Firebase-Locale"] = language
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, data, headers), timeout=TIMEOUT
            ) as answer:
                return json.loads(answer.read() or b"{}")
        except urllib.error.HTTPError as error:
            raise CloudError(self.reason(error)) from None
        except (OSError, ValueError):  # no connection, too slow, or a login page of a hotel network
            raise CloudError("OFFLINE") from None

    @staticmethod
    def reason(error) -> str:
        try:
            found = json.loads(error.read())
            found = (found[0] if isinstance(found, list) else found)["error"]
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            return "OFFLINE" if error.code >= 500 else f"HTTP_{error.code}"
        if error.code >= 500:
            return "OFFLINE"
        message = str(found.get("message", ""))
        if message.startswith("The database") or "API has not been used" in message:
            return "NO_DATABASE"  # the project has no Firestore database yet
        # Accounts name the reason in the message, the database in the status.
        word = message.split(" ")[0].rstrip(":")
        return (
            word
            if word and word == word.upper() and "_" in word
            else found.get("status", f"HTTP_{error.code}")
        )

    # --- accounts -----------------------------------------------------------------
    def account(self, method: str, body: dict, language: str = "") -> dict:
        return self.call(f"{self.auth}/accounts:{method}?key={self.key}", body, language=language)

    def enter(self, method: str, email: str, password: str) -> Session:
        found = self.account(method, {"email": email, "password": password, "returnSecureToken": True})
        until = time.time() + int(found["expiresIn"])
        return Session(found["localId"], found["refreshToken"], found["idToken"], until)

    def sign_up(self, email: str, password: str) -> Session:
        return self.enter("signUp", email, password)

    def sign_in(self, email: str, password: str) -> Session:
        return self.enter("signInWithPassword", email, password)

    def reset_password(self, email: str, language: str) -> None:
        """Firebase sends a mail with a link."""
        self.account("sendOobCode", {"requestType": "PASSWORD_RESET", "email": email}, language)

    def delete_user(self, session: Session) -> None:
        self.account("delete", {"idToken": self.token(session)})

    def token(self, session: Session) -> str:
        """A token that is valid for at least five more minutes."""
        if session.expires < time.time() + 300:
            body = {"grant_type": "refresh_token", "refresh_token": session.refresh}
            found = self.call(f"{self.tokens}/token?key={self.key}", body, form=True)
            session.token, session.refresh = found["id_token"], found["refresh_token"]
            session.expires = time.time() + int(found["expires_in"])
        return session.token

    # --- data -----------------------------------------------------------------------
    def address(self, path: str) -> str:
        return f"{self.store}/{self.root}" + "".join(
            f"/{urllib.parse.quote(p, safe='')}" for p in path.split("/")
        )

    def get(self, session: Session, path: str) -> dict | None:
        try:
            found = self.call(self.address(path), token=self.token(session))
        except CloudError as error:
            if error.code == "NOT_FOUND":
                return None
            raise
        return {key: unpack(value) for key, value in found.get("fields", {}).items()}

    def write(self, path: str, data: dict, new: bool = False) -> dict:
        """One change for commit(). new: only if there is nothing at this place yet."""
        change = {"update": {"name": f"{self.root}/{path}", "fields": pack(data)["mapValue"]["fields"]}}
        return {**change, "currentDocument": {"exists": False}} if new else change

    def remove(self, path: str) -> dict:
        return {"delete": f"{self.root}/{path}"}

    def commit(self, session: Session, changes: list[dict]) -> None:
        """All changes together, or none of them."""
        self.call(f"{self.store}/{self.root}:commit", {"writes": changes}, self.token(session))

    def top(self, session: Session, path: str, field: str, limit: int) -> list[tuple[str, dict]]:
        """The documents of a collection with the highest values, as (id, data)."""
        parent, _, collection = path.rpartition("/")
        query = {
            "from": [{"collectionId": collection}],
            "orderBy": [{"field": {"fieldPath": field}, "direction": "DESCENDING"}],
            "limit": limit,
        }
        found = self.call(f"{self.address(parent)}:runQuery", {"structuredQuery": query}, self.token(session))
        return [
            (row["document"]["name"].rpartition("/")[2], unpack({"mapValue": row["document"]}))
            for row in found
            if "document" in row
        ]
