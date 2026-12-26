def linear_search(items, wanted):
    """The first index of a value, or None."""
    for index, item in enumerate(items):
        if item == wanted:
            return index
    return None


def binary_search(items, wanted):
    """The index of a value in a sorted list, or None."""
    low, high = 0, len(items) - 1
    while low <= high:
        middle = (low + high) // 2
        if items[middle] == wanted:
            return middle
        if items[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return None


def selection_sort(items):
    """Always put the smallest remaining element in front."""
    items = items[:]
    for start in range(len(items)):
        smallest = start
        for index in range(start + 1, len(items)):
            if items[index] < items[smallest]:
                smallest = index
        items[start], items[smallest] = items[smallest], items[start]
    return items


def merge(left, right):
    """Join two sorted lists."""
    result = []
    a = b = 0
    while a < len(left) and b < len(right):
        if right[b] < left[a]:
            result.append(right[b])
            b += 1
        else:
            result.append(left[a])
            a += 1
    return result + left[a:] + right[b:]


def merge_sort(items):
    """Sort both halves and merge them."""
    if len(items) < 2:
        return items[:]
    middle = len(items) // 2
    return merge(merge_sort(items[:middle]), merge_sort(items[middle:]))


if __name__ == "__main__":
    cards = [7, 3, 9, 1, 4]
    print(selection_sort(cards), merge_sort(cards))
    print(binary_search(merge_sort(cards), 7))
