class Chest:
    """A chest full of toys."""

    def __init__(self, *toys):
        self.toys = list(toys)

    def __repr__(self):
        return f"Chest({', '.join(map(repr, self.toys))})"

    def __len__(self):
        return len(self.toys)

    def __iter__(self):
        return iter(self.toys)

    def __getitem__(self, place):
        return self.toys[place]

    def __add__(self, other):
        return Chest(*self, *other)

    def __eq__(self, other):
        return isinstance(other, Chest) and sorted(self.toys) == sorted(other.toys)
