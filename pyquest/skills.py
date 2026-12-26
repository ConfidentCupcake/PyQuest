"""How well a topic is known, worked out from the answers. Without any drawing."""

from datetime import date

ENOUGH = 10  # so many different questions make a full bar possible
FRESH, FADED = 30, 210  # days: until then a topic does not fade, and from then on not any more
LEAST = 0.4  # what is left of a topic that was not practised for a long time


def fade(days: int) -> float:
    share = max(0.0, min(1.0, (days - FRESH) / (FADED - FRESH)))
    return 1 - share * (1 - LEAST)


def strength(chapter, save) -> float | None:
    """From 0 to 1, or None when no question of this chapter was answered yet."""
    today, values = date.fromisoformat(save.today()), []
    for question in chapter.drills:
        entry = save["memory"].get(question["id"])
        if entry:
            _, _, right, wrong, last = entry
            days = (today - date.fromisoformat(last)).days if last else FADED
            values.append(right / (right + wrong) * fade(days))
    return sum(values) / max(ENOUGH, len(values)) if values else None


def overview(course, save) -> dict:
    """Chapter id -> strength, for every chapter with answers."""
    found = {chapter.id: strength(chapter, save) for chapter in course.chapters}
    return {key: value for key, value in found.items() if value is not None}


def strongest(course, save, count: int = 3) -> list:
    known = overview(course, save)
    best = sorted((key for key in known if known[key] >= 0.6), key=lambda key: -known[key])
    return [course.by_id[key] for key in best[:count]]


def weakest(course, save, count: int = 3) -> list:
    """What to practise next: the weakest topics that were already begun."""
    known = overview(course, save)
    return [course.by_id[key] for key in sorted(known, key=known.get) if known[key] < 0.8][:count]
