# Search and sort race


def linear_search(items, wanted):
    """The first index of a value, or None."""
    for index, item in enumerate(items):
        if item == wanted:
            return index
    return None


if __name__ == "__main__":
    print(linear_search([4, 8, 15], 8))
