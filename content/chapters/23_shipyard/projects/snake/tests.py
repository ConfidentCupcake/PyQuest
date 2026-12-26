from pq import eq, get


def snake():
    return get("main", "Snake")(6, 5)


def test_move():
    "Moves and turns | Bewegt sich und biegt ab"
    s = snake()
    eq(s.step((5, 4)), False, "step() without food")
    eq(s.body, [(3, 0), (2, 0), (1, 0)], "body")
    s.turn(0, 1)
    s.step((5, 4))
    eq(s.body[0], (3, 1), "the head after turning down")


def test_back():
    "Never straight back | Nie direkt zurück"
    s = snake()
    s.turn(-1, 0)
    s.step((5, 4))
    eq(s.body[0], (3, 0), "the head after turn(-1, 0)")


def test_grow():
    "Grows when it eats | Wächst beim Fressen"
    s = snake()
    eq(s.step((3, 0)), True, "step() onto the food")
    eq(len(s.body), 4, "len(body)")


def test_dead():
    "Walls and its own body | Wände und der eigene Körper"
    s = snake()
    s.turn(0, -1)
    s.step((5, 4))
    eq(s.dead, True, "dead after the wall")
    s = snake()
    for food in ((3, 0), (4, 0)):
        s.step(food)
    for way in ((0, 1), (-1, 0), (0, -1)):
        s.turn(*way)
        s.step((9, 9))
    eq(s.dead, True, "dead after biting itself")


def test_tail():
    "The end of the tail is free | Das Schwanzende ist frei"
    s = snake()
    s.step((3, 0))
    for way in ((0, 1), (-1, 0), (0, -1)):
        s.turn(*way)
        s.step((9, 9))
    eq(s.dead, False, "dead after following the tail")
