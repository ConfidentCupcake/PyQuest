"""The outfits of your character: which ones there are, and what unlocks them. Without any drawing."""

FIRST = ("Boy", "Villager3", "Villager4", "Woman", "EggGirl", "Villager2")  # to choose from at the start
# XP is only a threshold here. It is never spent, so nobody loses a level.
XP = {
    "Villager": 150,
    "Hunter": 350,
    "OldMan2": 600,
    "Princess": 1000,
    "Villager5": 1500,
    "Noble": 2200,
    "FighterRed": 3000,
    "OldMan": 4000,
    "Monk": 5200,
    "Eskimo": 6500,
    "OldMan3": 8000,
    "RobotGreen": 10000,
    "Samurai": 12000,
}
# For special things: (what, how much of it)
SPECIAL = {
    "Knight": ("bosses", 5),
    "OldWoman": ("quests", 3),
    "Inspector": ("quests", 8),
    "Master": ("rush", 1),
    "Sultan": ("town", 1),
    "SorcererBlack": ("harbour", 1),
    "RobotGrey": ("island", 1),
}
LOOKS = (*FIRST, *XP, *SPECIAL)


def reached(what: str, course, save) -> float:
    """How much of something special a player has."""
    if what == "rush":
        return int("arcade/rush" in save["practice"])
    if what in ("bosses", "quests"):
        return len(save[what])
    return course.share_done(what, save) if course.on_map(what) else 0


def is_open(look: str, course, save) -> bool:
    if look in FIRST or save.options["free_play"]:
        return True
    if look in XP:
        return save["xp"] >= XP[look]
    what, count = SPECIAL[look]
    return reached(what, course, save) >= count


def unlocked(course, save) -> list[str]:
    return [look for look in LOOKS if is_open(look, course, save)]
