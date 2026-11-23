import math
import pytest

from get_factors import get_factors


def test_one():
    assert get_factors(1) == []


@pytest.mark.parametrize("n,expected", [
    (2, [2]),
    (3, [3]),
    (5, [5]),
    (7, [7]),
    (11, [11]),
    (13, [13]),
    (97, [97]),
    (101, [101]),
    (7919, [7919]),
])
def test_primes(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("n,expected", [
    (4, [2, 2]),
    (6, [2, 3]),
    (8, [2, 2, 2]),
    (9, [3, 3]),
    (10, [2, 5]),
    (12, [2, 2, 3]),
    (15, [3, 5]),
    (16, [2, 2, 2, 2]),
    (25, [5, 5]),
    (27, [3, 3, 3]),
    (49, [7, 7]),
    (100, [2, 2, 5, 5]),
    (121, [11, 11]),
    (169, [13, 13]),
    (360, [2, 2, 2, 3, 3, 5]),
    (1001, [7, 11, 13]),
    (1024, [2] * 10),
    (2 * 3 * 5 * 7 * 11 * 13, [2, 3, 5, 7, 11, 13]),
])
def test_composites(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 31, 101])
def test_prime_squares(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p,q", [(2, 3), (3, 5), (5, 7), (7, 11), (11, 13), (101, 103)])
def test_semiprimes(p, q):
    assert get_factors(p * q) == [p, q]


def test_prime_squared_times_larger_prime():
    assert get_factors(4 * 7) == [2, 2, 7]
    assert get_factors(9 * 11) == [3, 3, 11]


def test_large_prime_factor_remaining():
    assert get_factors(2 * 9973) == [2, 9973]


def test_sorted_and_product():
    for n in range(1, 500):
        f = get_factors(n)
        assert f == sorted(f)
        assert math.prod(f) == n


def test_all_factors_prime_small_range():
    def is_prime(k):
        return k >= 2 and all(k % d for d in range(2, int(k ** 0.5) + 1))

    for n in range(2, 300):
        assert all(is_prime(p) for p in get_factors(n))


def test_prime_n_range():
    for n in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        assert get_factors(n) == [n]


def test_returns_list():
    assert isinstance(get_factors(12), list)
    assert isinstance(get_factors(1), list)


def test_power_of_two_large():
    assert get_factors(2 ** 20) == [2] * 20
