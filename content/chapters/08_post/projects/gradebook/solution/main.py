def add_points(book, name, points):
    """Add one result to a student's list."""
    if name not in book:
        book[name] = []
    book[name].append(points)


def average(points):
    """The average of a list of points, or None without points."""
    if not points:
        return None
    return sum(points) / len(points)


def best_students(book):
    """Everybody who shares the highest average."""
    averages = {}
    for name, points in book.items():
        if points:
            averages[name] = average(points)
    if not averages:
        return []
    best = max(averages.values())
    return [name for name, value in averages.items() if value == best]


def report(book):
    """A table with one line per student."""
    lines = []
    for name in sorted(book):
        value = average(book[name])
        if value is None:
            lines.append(f"{name:<10}{'-':>6}")
        else:
            lines.append(f"{name:<10}{value:>6.1f}")
    return "\n".join(lines)


def failed(book, limit=50):
    """Everybody with at least one result below the limit."""
    names = set()
    for name, points in book.items():
        for result in points:
            if result < limit:
                names.add(name)
    return names


def main():
    book = {"Ann": [90, 80], "Ben": []}
    add_points(book, "Cem", 45)
    add_points(book, "Dora", 85)
    print(report(book))
    print("Best:", ", ".join(best_students(book)))
    print("Below 50:", failed(book))


if __name__ == "__main__":
    main()
