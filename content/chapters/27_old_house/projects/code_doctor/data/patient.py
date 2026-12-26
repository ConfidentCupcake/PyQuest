FREE_FROM = 50


def shipping(t, w):
    """What the parcel costs."""
    if t >= FREE_FROM:
        return 0
    if w > 20:
        return 12.5
    return 4.9


def weight(l):
    s = 0
    for x in l:
        s += x
    return s + 0.3
