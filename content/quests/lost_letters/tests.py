from pq import eq, get


def test_rounds():
    "Names by address | Namen nach Adresse"
    rounds = get("main", "rounds")
    eq(rounds(["Ann, 5 Hill", "Cem, 2 Bay", "Ben, 5 Hill"]), {"5 Hill": ["Ann", "Ben"], "2 Bay": ["Cem"]}, "3 letters")


def test_spaces():
    "Spaces and doubles do not matter | Leerzeichen und Doppeltes sind egal"
    rounds = get("main", "rounds")
    eq(rounds(["Ben, 1 Bay", "Ann,1 Bay ", " Ben ,  1 Bay"]), {"1 Bay": ["Ann", "Ben"]}, "doubles")


def test_empty():
    "No letters | Keine Briefe"
    eq(get("main", "rounds")([]), {}, "rounds([])")
