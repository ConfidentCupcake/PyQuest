def factorial(n):
    """n * (n - 1) * ... * 1"""
    if n == 0:
        return 1
    return n * factorial(n - 1)


def sum_digits(n):
    """The sum of all digits of a whole number."""
    if n < 10:
        return n
    return n % 10 + sum_digits(n // 10)


def nested_sum(items):
    """The sum of all numbers, however deep they are."""
    total = 0
    for item in items:
        if isinstance(item, list):
            total += nested_sum(item)
        else:
            total += item
    return total


def flatten(items):
    """All values in one flat list."""
    result = []
    for item in items:
        if isinstance(item, list):
            result += flatten(item)
        else:
            result.append(item)
    return result


if __name__ == "__main__":
    print(factorial(5))
    print(sum_digits(4096))
    print(nested_sum([1, [2, 3], [4, [5]]]))
    print(flatten([1, [2, [3]]]))
