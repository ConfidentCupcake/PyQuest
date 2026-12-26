# Grade book


def add_points(book, name, points):
    """Add one result to a student's list."""


def average(points):
    """The average of a list of points."""
    return sum(points) / len(points)


def main():
    book = {"Ann": [90, 80], "Ben": []}
    add_points(book, "Cem", 70)
    print(book)


if __name__ == "__main__":
    main()
