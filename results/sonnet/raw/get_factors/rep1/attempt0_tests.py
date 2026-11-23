import math
import pytest

from get_factors import get_factors


def test_one():
    assert get_factors(1) == []


@pytest.mark.parametrize("n,expected", [
    (2, [2]),
    (3, [3]),
    (4, [2, 2]),
    (5, [5]),
    (6, [2, 3]),
    (7, [7]),
    (8, [2, 2, 2]),
    (9, [3, 3]),
    (10, [2, 5]),
    (12, [2, 2, 3]),
    (15, [3, 5]),
    (16, [2, 2, 2, 2]),
    (25, [5, 5]),
    (27, [3, 3, 3]),
    (49, [7, 7]),
    (97, [97]),
    (100, [2, 2, 5, 5]),
    (101, [101]),
    (121, [11, 11]),
    (169, [13, 13]),
    (210, [2, 3, 5, 7]),
    (360, [2, 2, 2, 3, 3, 5]),
    (1024, [2] * 10),
    (999, [3, 3, 3, 37]),
    (1001, [7, 11, 13]),
    (7919, [7919]),
    (10007, [10007]),
    (65536, [2] * 16),
    (9973 * 2, [2, 9973]),
    (100003 * 3, [3, 100003]),
    (104729 * 104729, [104729, 104729]),
    (2 * 3 * 5 * 7 * 11 * 13, [2, 3, 5, 7, 11, 13]),
    (3 * 3 * 5 * 11, [3, 3, 5, 11]),
    (2 * 101, [2, 101]),
    (31 * 37, [31, 37]),
    (999983, [999983]),
])
def test_known_values(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47])
def test_primes_return_self(p):
    assert get_factors(p) == [p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 101])
def test_prime_squares(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p,q", [(2, 3), (3, 5), (5, 7), (7, 11), (11, 13), (2, 97), (3, 101)])
def test_semiprimes_sorted(p, q):
    assert get_factors(p * q) == [p, q]


@pytest.mark.parametrize("n", list(range(1, 300)))
def test_product_and_sorted_and_prime(n):
    f = get_factors(n)
    assert math.prod(f) == n
    assert f == sorted(f)
    for x in f:
        assert x >= 2
        assert all(x % d for d in range(2, int(x ** 0.5) + 1))


def test_returns_list():
    assert isinstance(get_factors(12), list)
    assert isinstance(get_factors(1), list)
    assert isinstance(get_factors(13), list)
