from pq import eq, get


def test_groups():
    "Finds the groups | Findet die Gruppen"
    groups = get("main", "groups")
    eq(groups(["tea", "pot", "Eat", "top", "cup"]), [["Eat", "tea"], ["pot", "top"]], "groups(...)")
    eq(groups(["aab", "abb"]), [], 'groups(["aab", "abb"])')
    eq(groups([]), [], "groups([])")


def test_input_stays():
    "The given list stays | Die übergebene Liste bleibt"
    words = ["pots", "tops", "stop"]
    get("main", "groups")(words)
    eq(words, ["pots", "tops", "stop"], "words")
