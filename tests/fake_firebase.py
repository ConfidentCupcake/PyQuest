"""A small stand-in for Firebase on this computer. It knows the same web addresses as the real one.

The checks in allowed() follow online/firestore.rules. The rules themselves can only be tested by
Firebase: tools/check_online.py does that with a real project.
"""

import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from pyquest.firebase import unpack


class Refused(Exception):
    def __init__(self, status: int, message: str, name: str = "INVALID_ARGUMENT"):
        self.status, self.body = status, {"error": {"code": status, "message": message, "status": name}}


class FakeFirebase:
    def __init__(self):
        self.users, self.docs, self.mails, self.calls = {}, {}, [], []
        self.broken = False  # True: answers like a server that has problems
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def answer(self):
                length = int(self.headers.get("Content-Length") or 0)
                body, status = self.rfile.read(length).decode(), 200
                try:
                    if fake.broken:
                        raise Refused(503, "The service is unavailable", "UNAVAILABLE")
                    result = fake.handle(self.command, urlparse(self.path), body, dict(self.headers))
                except Refused as error:
                    status, result = error.status, error.body
                data = json.dumps(result).encode()
                self.send_response(status)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = do_POST = answer

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{self.server.server_port}"
        self.config = {"apiKey": "key", "projectId": "demo-pyquest"}
        self.config |= {"authUrl": f"{base}/auth", "tokenUrl": f"{base}/token", "storeUrl": f"{base}/v1"}

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    # --- accounts ------------------------------------------------------------------
    def handle(self, method, url, body, headers):
        path = url.path
        self.calls.append(path)
        if path.startswith("/token"):
            refresh = parse_qs(body)["refresh_token"][0]
            uid = refresh.removeprefix("refresh-")
            if uid not in {user["uid"] for user in self.users.values()}:
                raise Refused(400, "TOKEN_EXPIRED")
            return {"id_token": f"id-{uid}", "refresh_token": refresh, "expires_in": "3600", "user_id": uid}
        if path.startswith("/auth"):
            return self.auth(path.rpartition(":")[2], json.loads(body))
        uid = headers.get("Authorization", "").removeprefix("Bearer id-")
        path = unquote(path.removeprefix("/v1/"))
        if path.endswith(":commit"):
            return self.commit(uid, json.loads(body)["writes"])
        if path.endswith(":runQuery"):
            query = json.loads(body)["structuredQuery"]
            return self.query(
                uid, f"{path.removesuffix(':runQuery')}/{query['from'][0]['collectionId']}/", query
            )
        return self.read(uid, path)

    def auth(self, method, body):
        if method == "sendOobCode":
            self.mails.append(body["email"])
            return {}
        if method == "delete":
            uid = body["idToken"].removeprefix("id-")
            self.users = {email: user for email, user in self.users.items() if user["uid"] != uid}
            return {}
        email, password = body["email"], body["password"]
        user = self.users.get(email)
        if method == "signUp":
            if user:
                raise Refused(400, "EMAIL_EXISTS")
            if len(password) < 6:
                raise Refused(400, "WEAK_PASSWORD : Password should be at least 6 characters")
            user = self.users[email] = {"uid": f"u{time.monotonic_ns()}", "password": password}
        elif not user or user["password"] != password:
            raise Refused(400, "INVALID_LOGIN_CREDENTIALS")
        uid = user["uid"]
        return {"localId": uid, "idToken": f"id-{uid}", "refreshToken": f"refresh-{uid}", "expiresIn": "3600"}

    # --- data -----------------------------------------------------------------------
    def read(self, uid, path):
        kind, *rest = path.partition("/documents/")[2].split("/")
        if not uid or (kind == "players" and rest[0] != uid):
            raise Refused(403, "Missing or insufficient permissions.", "PERMISSION_DENIED")
        if path not in self.docs:
            raise Refused(404, f'Document "{path}" not found.', "NOT_FOUND")
        return {"name": path, "fields": self.docs[path]}

    def query(self, uid, start, query):
        if not uid or query["limit"] > 50:
            raise Refused(403, "Missing or insufficient permissions.", "PERMISSION_DENIED")
        field = query["orderBy"][0]["field"]["fieldPath"]
        found = [(name, doc) for name, doc in self.docs.items() if name.startswith(start)]
        found.sort(key=lambda entry: -unpack(entry[1][field]))
        rows = [{"document": {"name": n, "fields": d}, "readTime": "now"} for n, d in found[: query["limit"]]]
        return rows or [{"readTime": "now"}]

    def commit(self, uid, writes):
        after = dict(self.docs)
        for write in writes:
            if "delete" in write:
                after.pop(write["delete"], None)
            else:
                name = write["update"]["name"]
                if write.get("currentDocument") == {"exists": False} and name in self.docs:
                    raise Refused(409, f"Document already exists: {name}", "ALREADY_EXISTS")
                after[name] = write["update"]["fields"]
        for write in writes:
            if not self.allowed(uid, write.get("delete") or write["update"]["name"], after):
                raise Refused(403, "Missing or insufficient permissions.", "PERMISSION_DENIED")
        self.docs = after
        return {"writeResults": [{}] * len(writes)}

    def allowed(self, uid, path, after) -> bool:
        def doc(source, name):
            fields = source.get(f"{root}/documents/{name}")
            return unpack({"mapValue": {"fields": fields}}) if fields is not None else None

        root, _, name = path.partition("/documents/")
        kind, first, *rest = name.split("/")
        old, new = doc(self.docs, name), doc(after, name)
        if kind == "names":
            if old and old["uid"] != uid:
                return False
            return new is None or (new["uid"] == uid and new["name"].lower() == first)
        if kind == "players":
            if first != uid:
                return False
            return new is None or doc(after, f"names/{new['key']}") == {"uid": uid, "name": new["name"]}
        if rest[-1] != uid:
            return False
        if new is None:
            return True
        profile = doc(after, f"players/{uid}")
        return (
            0 < new["points"] <= self.most(first)
            and bool(profile)
            and new["name"] == profile["name"]
            and (old is None or new["points"] >= old["points"])
        )

    @staticmethod
    def most(board: str) -> int:
        kind, _, rest = board.partition(":")
        if kind == "typing":
            return 350
        if re.fullmatch(r"arcade:drill:(10|20|30)", board):
            return int(board.split(":")[2]) * 100
        return {"arcade:drill:0": 100_000, "course:points": 500_000, "course:xp": 100_000}.get(
            board, {"arcade": 1000, "daily": 1000, "golf": 1000, "chapter": 30_000}.get(kind, 0)
        )
