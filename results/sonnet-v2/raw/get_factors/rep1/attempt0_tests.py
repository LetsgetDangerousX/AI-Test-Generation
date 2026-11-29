import math

import pytest

from get_factors import get_factors


def _is_prime(k):
    return k >= 2 and all(k % d != 0 for d in range(2, math.isqrt(k) + 1))


def test_one_has_no_prime_factors():
    assert get_factors(1) == []


@pytest.mark.parametrize(
    "n",
    [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 97, 101, 7919, 104729, 1000003],
)
def test_prime_returns_itself(n):
    assert get_factors(n) == [n]


def test_large_mersenne_prime():
    assert get_factors(2147483647) == [2147483647]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 7919])
def test_square_of_prime(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 101])
def test_cube_of_prime(p):
    assert get_factors(p ** 3) == [p, p, p]


@pytest.mark.parametrize(
    "n, expected",
    [
        (4, [2, 2]),
        (6, [2, 3]),
        (8, [2, 2, 2]),
        (9, [3, 3]),
        (10, [2, 5]),
        (12, [2, 2, 3]),
        (15, [3, 5]),
        (18, [2, 3, 3]),
        (24, [2, 2, 2, 3]),
        (35, [5, 7]),
        (60, [2, 2, 3, 5]),
        (97 * 2, [2, 97]),
        (100, [2, 2, 5, 5]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (2310, [2, 3, 5, 7, 11]),
        (30030, [2, 3, 5, 7, 11, 13]),
        (101 * 103, [101, 103]),
        (997 * 1009, [997, 1009]),
        (2 * 1000003, [2, 1000003]),
        (600851475143, [71, 839, 1471, 6857]),
    ],
)
def test_composite_factorization(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("exponent", [1, 2, 10, 30, 100])
def test_power_of_two(exponent):
    assert get_factors(2 ** exponent) == [2] * exponent


def test_power_of_three():
    assert get_factors(3 ** 20) == [3] * 20


def test_result_is_list_of_ints():
    result = get_factors(84)
    assert type(result) is list
    assert all(type(f) is int for f in result)


@pytest.mark.parametrize("n", [1, 7, 12])
def test_mutating_result_does_not_affect_later_calls(n):
    first = get_factors(n)
    expected = list(first)
    first.append(999)
    assert get_factors(n) == expected


@pytest.mark.parametrize("start", [1, 501, 1001, 1501])
def test_factorization_properties_over_range(start):
    for n in range(start, start + 500):
        factors = get_factors(n)
        assert math.prod(factors) == n
        assert factors == sorted(factors)
        assert all(_is_prime(f) for f in factors)
