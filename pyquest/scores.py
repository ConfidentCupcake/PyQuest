"""Points and high scores, without any drawing.

A board is a name such as "typing/en/time/30", "arcade/drill/10", "school/boss" or
"school/lesson/print". A save file keeps the best rounds of its player for every board.
"""

from dataclasses import dataclass, field

FULL = 1000  # points for a perfect round


def points(
    right: int, total: int, seconds: float, par: float, lives: float, won: bool, full: int = FULL
) -> int:
    """70 % for right answers, 20 % for speed, 10 % for the lives that are left.

    par is the time for one answer at which the speed stops to count. lives goes from 0 to 1.
    """
    if not total or not right:
        return 0
    share, speed = right / total, max(0.0, 1 - seconds / right / par)
    return round(full * (0.7 * share + 0.2 * share * speed + 0.1 * lives * won))


@dataclass
class Row:
    """One line of a board."""

    name: str
    me: bool
    points: float
    info: dict = field(default_factory=dict)
    day: str = ""
    look: str = ""  # the picture of the player


def rows(board: str, everyone: list[tuple], every_round: bool = False) -> list[Row]:
    """The best round of every player, or all rounds. everyone holds (name, is it me, save data)."""
    found = [
        Row(name, me, *entry, look=data.get("look", ""))
        for name, me, data in everyone
        for entry in data["scores"].get(board, [])[: None if every_round else 1]
    ]
    return sorted(found, key=lambda row: (-row.points, row.day))


# --- the course ------------------------------------------------------------------------
def guesses(lesson) -> int:
    """How often a lesson asks what a program will print."""
    return sum(getattr(block, "mode", "") == "predict" for page in lesson.pages for block in page)


def boards_of(chapter) -> list[str]:
    """Everything in a building that gives points and can be improved."""
    lessons = [f"lesson/{lesson.id}" for lesson in chapter.lessons if guesses(lesson)]
    games = [name for name in chapter.games if name != "bug"]
    return [f"{chapter.id}/{name}" for name in (*lessons, "drill", *games, "boss")]


def chapter_row(chapters: list, name: str, me: bool, data: dict) -> Row:
    """The sum of the best rounds in these chapters."""
    boards = [board for chapter in chapters for board in boards_of(chapter)]
    best = [data["scores"][board][0][0] for board in boards if data["scores"].get(board)]
    return Row(name, me, sum(best), {"done": len(best), "of": len(boards)}, look=data.get("look", ""))


def chapter_rows(chapters: list, everyone: list[tuple]) -> list[Row]:
    found = [chapter_row(chapters, *player) for player in everyone]
    return sorted((row for row in found if row.points), key=lambda row: -row.points)


def xp_rows(everyone: list[tuple]) -> list[Row]:
    found = [
        Row(
            name,
            me,
            data["xp"],
            {kind: len(data[kind]) for kind in ("lessons", "projects", "bosses")},
            look=data.get("look", ""),
        )
        for name, me, data in everyone
    ]
    return sorted((row for row in found if row.points), key=lambda row: -row.points)
