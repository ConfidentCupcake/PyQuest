# Recursion warm-ups


def factorial(n):
    """n * (n - 1) * ... * 1"""
    if n == 0:
        return 1


if __name__ == "__main__":
    print(factorial(5))
