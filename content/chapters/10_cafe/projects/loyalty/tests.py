from pq import eq, get, raises


def test_card():
    "A new card | Eine neue Karte"
    card = get("main", "Card")("Mia")
    eq(str(card), "Mia: 0/9", "str(card)")
    eq(card.buy(3), 3, "card.buy(3)")
    eq(card.stamps, 1, "card.stamps")


def test_tenth():
    "The tenth coffee is free | Der zehnte Kaffee ist gratis"
    card = get("main", "Card")("Mia")
    eq([card.buy(3) for _ in range(11)], [3] * 9 + [0, 3], "11 x card.buy(3)")
    eq(card.stamps, 1, "card.stamps")


def test_two_cards():
    "Two cards are independent | Zwei Karten sind unabhängig"
    Card = get("main", "Card")
    ann, ben = Card("Ann"), Card("Ben")
    ann.buy(2)
    eq((ann.stamps, ben.stamps), (1, 0), "stamps")


def test_negative():
    "A negative price | Ein negativer Preis"
    card = get("main", "Card")("Mia")
    raises(ValueError, card.buy, -1)
    eq(card.stamps, 0, "card.stamps")
