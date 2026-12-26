def pair_sum(numbers, goal):
    """The positions of two numbers whose sum is goal."""
    seen = {}
    for place, number in enumerate(numbers):
        if goal - number in seen:
            return seen[goal - number], place
        seen.setdefault(number, place)
    return None
