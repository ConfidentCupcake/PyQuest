from pq import eq, get

URL = "https://sea.example:8080/find?q=blue+tea&lang=en"


def test_parts():
    "parts() | parts()"
    parts = get("main", "parts")
    want = {"host": "sea.example", "path": "/find", "query": {"q": "blue tea", "lang": "en"}}
    eq(parts(URL), want, f"parts({URL!r})")
    eq(parts("http://sea.example/")["query"], {}, "the query of a plain address")


def test_page():
    "with_page() | with_page()"
    parts, with_page = get("main", "parts", "with_page")
    new = with_page(URL, 3)
    eq(parts(new)["query"], {"q": "blue tea", "lang": "en", "page": "3"}, "the query with page 3")
    eq(parts(with_page(new, 4))["query"]["page"], "4", "the page after a second change")
    eq(new.split("?")[0], URL.split("?")[0], "the part before the question mark")


def test_safe():
    "is_safe() | is_safe()"
    is_safe = get("main", "is_safe")
    eq(is_safe(URL), True, "is_safe(https...)")
    eq(is_safe("http://sea.example/https"), False, "is_safe(http...)")
