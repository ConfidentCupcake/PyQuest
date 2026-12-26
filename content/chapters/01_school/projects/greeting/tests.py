from pq import ok, run


def card(name, age):
    return run([name, age]).out.replace("? ", "?\n").replace(": *", ":\n*")


def test_name():
    "The card shows the name | Die Karte zeigt den Namen"
    ok("Mia" in card("Mia", 12), "The name Mia is missing.", "Der Name Mia fehlt.")
    ok(
        "Leo" in card("Leo", 30),
        "With the name Leo, the card must show Leo.",
        "Beim Namen Leo muss Leo auf der Karte stehen.",
    )


def test_age():
    "It shows the age next year | Sie zeigt das Alter im nächsten Jahr"
    ok(
        "13" in card("Mia", 12),
        "For age 12, the card must contain 13.",
        "Beim Alter 12 muss 13 auf der Karte stehen.",
    )
    ok(
        "31" in card("Leo", 30),
        "For age 30, the card must contain 31.",
        "Beim Alter 30 muss 31 auf der Karte stehen.",
    )


def test_frame():
    "There is a frame above and below | Oben und unten ist ein Rahmen"
    frames = [x for x in card("Mia", 12).splitlines() if len(x.strip()) > 2 and set(x.strip()) == {"*"}]
    ok(
        len(frames) >= 2,
        "Print one line of * above and one below.",
        "Gib oben und unten je eine Zeile aus * aus.",
    )


def stretch_width():
    "The frame is as wide as the text | Der Rahmen ist so breit wie der Text"
    for name in ("Al", "Maximiliane"):
        lines = [x.rstrip() for x in card(name, 12).splitlines() if x.strip()]
        frames = [i for i, x in enumerate(lines) if set(x.strip()) == {"*"}]
        ok(len(frames) >= 2, "The frame is missing.", "Der Rahmen fehlt.")
        inner = lines[frames[0] + 1 : frames[-1]]
        ok(
            inner and len(lines[frames[0]].strip()) == max(map(len, inner)),
            f"For the name {name}, the frame has another width than the text.",
            f"Beim Namen {name} ist der Rahmen nicht so breit wie der Text.",
        )
