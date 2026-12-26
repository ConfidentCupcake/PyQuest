from pq import eq, get, ok


def site(*titles):
    app, songs = get("main", "app", "songs")
    client = app.test_client()
    for title in titles:
        client.post("/songs", data={"title": title})
    return client, songs


def test_add():
    "POST /songs | POST /songs"
    client, songs = site()
    answer = client.post("/songs", data={"title": " Rain "})
    ok(answer.status_code in (302, 303), "The answer should be a redirect.", "Die Antwort soll eine Weiterleitung sein.")
    eq(songs, [{"title": "Rain", "votes": 0}], "songs")
    eq(client.post("/songs", data={"title": "  "}).status_code, 400, "an empty title / ein leerer Titel")


def test_vote():
    "POST /songs/<number>/vote | POST /songs/<number>/vote"
    client, songs = site("Rain", "Sun")
    client.post("/songs/1/vote")
    client.post("/songs/1/vote")
    eq([s["votes"] for s in songs], [0, 2], "votes")
    eq(client.post("/songs/9/vote").status_code, 404, "/songs/9/vote")


def test_home():
    "The page shows the best song first | Die Seite zeigt das beste Lied zuerst"
    client, _ = site("Rain", "Sun", "<b>Wind")
    client.post("/songs/1/vote")
    text = client.get("/").get_data(as_text=True)
    ok("Rain" in text and "Sun" in text, "A song is missing.", "Ein Lied fehlt.")
    ok(text.index("Sun") < text.index("Rain"), "Sun has more votes than Rain.", "Sun hat mehr Stimmen als Rain.")
    ok("<b>Wind" not in text, "Titles have to be escaped.", "Titel müssen entschärft werden.")


def test_api():
    "GET /api/songs | GET /api/songs"
    client, _ = site("Rain")
    eq(client.get("/api/songs").get_json(), {"songs": [{"title": "Rain", "votes": 0}]}, "/api/songs")


def stretch_twice():
    "No song twice | Kein Lied doppelt"
    client, songs = site("Rain")
    eq(client.post("/songs", data={"title": "RAIN"}).status_code, 409, "RAIN")
    eq(len(songs), 1, "len(songs)")
