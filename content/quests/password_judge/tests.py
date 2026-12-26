from pq import eq, get


def test_strong():
    "Four points are strong | Vier Punkte sind stark"
    strength = get("main", "strength")
    eq(strength("BlueTiger42"), "strong", 'strength("BlueTiger42")')


def test_okay():
    "Three points are okay | Drei Punkte sind in Ordnung"
    strength = get("main", "strength")
    for word in ("Tiger42", "bluetiger42", "BlueTigerFox", "myPassWord123"):
        eq(strength(word), "okay", f"strength({word!r})")


def test_weak():
    "Fewer points are weak | Weniger Punkte sind schwach"
    strength = get("main", "strength")
    for word in ("", "tiger", "PASSWORD1", "password", "12345678901password"):
        eq(strength(word), "weak", f"strength({word!r})")
