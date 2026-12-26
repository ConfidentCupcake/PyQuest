from pq import eq, get


def site():
    app = get("main", "App")()

    @app.route("/")
    def home():
        return "Welcome"

    @app.route("/form", methods=["GET", "POST"])
    def form():
        return "a form"

    @app.route("/hello/<name>")
    def hello(name):
        return f"Hello {name}"

    @app.route("/song/<int:number>")
    def song(number):
        return f"Song {number + 1}" if number < 9 else ("No such song", 404)

    @app.route("/<shop>/item/<int:number>")
    def item(shop, number):
        return f"{shop}: {number * 2}"

    return app


def check(method, path, want):
    eq(tuple(site().handle(method, path)), want, f"handle({method!r}, {path!r})")


def test_simple():
    "Simple addresses | Einfache Adressen"
    check("GET", "/", (200, "Welcome"))
    check("GET", "/form", (200, "a form"))
    check("POST", "/form", (200, "a form"))


def test_errors():
    "404 and 405 | 404 und 405"
    check("GET", "/cats", (404, "Not Found"))
    check("POST", "/", (405, "Method Not Allowed"))
    check("POST", "/cats", (404, "Not Found"))


def test_gaps():
    "Gaps in the address | Lücken in der Adresse"
    check("GET", "/hello/mia", (200, "Hello mia"))
    check("GET", "/hello/7", (200, "Hello 7"))
    check("GET", "/hello", (404, "Not Found"))
    check("GET", "/hello/mia/tom", (404, "Not Found"))


def test_numbers():
    "<int:number> gives a real number | <int:number> gibt eine echte Zahl"
    check("GET", "/song/3", (200, "Song 4"))
    check("GET", "/song/three", (404, "Not Found"))
    check("GET", "/tea/item/21", (200, "tea: 42"))


def test_status():
    "The function chooses the status | Die Funktion bestimmt den Status"
    check("GET", "/song/9", (404, "No such song"))


def test_decorator():
    "The function can still be used | Die Funktion bleibt benutzbar"
    app = get("main", "App")()

    @app.route("/tea")
    def tea():
        return "green"

    eq(tea(), "green", "tea()")


def stretch_order():
    "Addresses without gaps win | Adressen ohne Lücken gewinnen"
    app = get("main", "App")()
    app.route("/song/<name>")(lambda name: "gap")
    app.route("/song/new")(lambda: "new")
    eq(tuple(app.handle("GET", "/song/new")), (200, "new"), "handle('GET', '/song/new')")
