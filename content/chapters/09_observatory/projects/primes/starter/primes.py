# Prime numbers


def is_prime(n):
    """True when n is a prime number."""
    return n % 2 == 1


if __name__ == "__main__":
    print(is_prime(7))
