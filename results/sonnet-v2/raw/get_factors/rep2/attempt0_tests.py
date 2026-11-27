import math

import pytest

from get_factors import get_factors


def is_prime(k):
    if k < 2:
        return False
    return all(k % d != 0 for d in range(2, math.isqrt(k) + 1))


def test_one_has_no_factors():
    assert get_factors(1) == []


@pytest.mark.parametrize(
    "n",
    [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 97, 101, 7919],
)
def test_prime_returns_itself(n):
    assert get_factors(n) == [n]


@pytest.mark.parametrize(
    "n, expected",
    [
        (4, [2, 2]),
        (9, [3, 3]),
        (25, [5, 5]),
        (49, [7, 7]),
        (121, [11, 11]),
        (169, [13, 13]),
        (10201, [101, 101]),
    ],
)
def test_square_of_prime(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
        (8, [2, 2, 2]),
        (16, [2, 2, 2, 2]),
        (27, [3, 3, 3]),
        (125, [5, 5, 5]),
        (343, [7, 7, 7]),
        (1024, [2] * 10),
        (729, [3] * 6),
    ],
)
def test_prime_powers(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
        (6, [2, 3]),
        (10, [2, 5]),
        (12, [2, 2, 3]),
        (15, [3, 5]),
        (18, [2, 3, 3]),
        (35, [5, 7]),
        (77, [7, 11]),
        (100, [2, 2, 5, 5]),
        (360, [2, 2, 2, 3, 3, 5]),
        (2310, [2, 3, 5, 7, 11]),
        (202, [2, 101]),
        (303, [3, 101]),
    ],
)
def test_composite_numbers(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
        (999983, [999983]),
        (1000003, [1000003]),
        (2147483647, [2147483647]),
        (994009, [997, 997]),
        (997 * 1009, [997, 1009]),
        (2 * 999983, [2, 999983]),
        (1000000, [2] * 6 + [5] * 6),
    ],
)
def test_larger_inputs(n, expected):
    assert get_factors(n) == expected


def test_large_power_of_two():
    assert get_factors(2**60) == [2] * 60


@pytest.mark.parametrize("n", [1, 2, 100, 101])
def test_returns_list(n):
    assert isinstance(get_factors(n), list)


@pytest.mark.parametrize("n", [12, 97, 100, 360])
def test_factors_are_ints(n):
    assert all(type(f) is int for f in get_factors(n))


def test_repeated_calls_are_independent():
    first = get_factors(12)
    first.append(999)
    assert get_factors(12) == [2, 2, 3]


def test_mutating_result_for_one_does_not_leak():
    first = get_factors(1)
    first.append(999)
    assert get_factors(1) == []


def test_properties_hold_for_small_range():
    for n in range(1, 3001):
        factors = get_factors(n)
        assert math.prod(factors) == n, n
        assert factors == sorted(factors), n
        assert all(is_prime(f) for f in factors), n
