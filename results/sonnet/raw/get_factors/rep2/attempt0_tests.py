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
    (11, [11]),
    (12, [2, 2, 3]),
    (13, [13]),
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
    (1001, [7, 11, 13]),
    (7919, [7919]),
    (7921, [89, 89]),
    (9973 * 9973, [9973, 9973]),
    (2 * 3 * 3 * 5 * 7 * 7, [2, 3, 3, 5, 7, 7]),
    (2 ** 20, [2] * 20),
    (3 ** 10, [3] * 10),
    (999983, [999983]),
    (999983 * 2, [2, 999983]),
    (2 * 1000003, [2, 1000003]),
])
def test_known(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 101, 211])
def test_prime_squares(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p,q", [(2, 3), (3, 5), (5, 7), (7, 11), (11, 13), (2, 101), (13, 17)])
def test_semiprimes(p, q):
    assert get_factors(p * q) == [p, q]


@pytest.mark.parametrize("n", list(range(1, 300)))
def test_product_and_sorted(n):
    f = get_factors(n)
    assert f == sorted(f)
    assert math.prod(f) == n
    for x in f:
        assert x >= 2
        assert all(x % d for d in range(2, int(x ** 0.5) + 1))


def test_returns_list():
    assert isinstance(get_factors(12), list)
    assert isinstance(get_factors(1), list)
