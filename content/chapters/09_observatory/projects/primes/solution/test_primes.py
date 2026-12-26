from primes import is_prime, primes_up_to


def test_small_numbers():
    assert not is_prime(0)
    assert not is_prime(1)
    assert is_prime(2)
    assert is_prime(3)


def test_squares():
    assert not is_prime(9)
    assert not is_prime(25)


def test_normal():
    assert is_prime(7)
    assert not is_prime(8)
    assert is_prime(97)


def test_list():
    assert primes_up_to(10) == [2, 3, 5, 7]
