import math

import pytest

from gcd import gcd


def test_docstring_example():
    assert gcd(35, 21) == 7


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (21, 35, 7),
        (12, 18, 6),
        (18, 12, 6),
        (48, 180, 12),
        (270, 192, 6),
        (1071, 462, 21),
        (100, 75, 25),
        (36, 60, 12),
    ],
)
def test_common_pairs(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize(
    "a, b",
    [(2, 3), (3, 2), (8, 9), (17, 13), (35, 64), (101, 103)],
)
def test_coprime_pairs_return_one(a, b):
    assert gcd(a, b) == 1


@pytest.mark.parametrize("n", [1, 2, 7, 100, 10**20])
def test_second_argument_zero(n):
    assert gcd(n, 0) == n


@pytest.mark.parametrize("n", [1, 2, 7, 100, 10**20])
def test_first_argument_zero(n):
    assert gcd(0, n) == n


def test_both_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("n", [1, 2, 13, 100, 999983])
def test_equal_arguments(n):
    assert gcd(n, n) == n


@pytest.mark.parametrize("n", [1, 2, 17, 1000])
def test_one_with_any_number(n):
    assert gcd(1, n) == 1
    assert gcd(n, 1) == 1


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (5, 25, 5),
        (25, 5, 5),
        (14, 42, 14),
        (42, 14, 14),
        (1000000, 10, 10),
    ],
)
def test_one_divides_the_other(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (64, 48, 16),
        (1024, 4096, 1024),
        (81, 54, 27),
        (360, 840, 120),
    ],
)
def test_repeated_prime_factors(a, b, expected):
    assert gcd(a, b) == expected


def test_large_integers_with_known_factor():
    factor = 10**30 + 57
    assert gcd(factor * 35, factor * 21) == factor * 7


def test_large_powers_of_two():
    assert gcd(2**200, 2**150) == 2**150


def test_large_consecutive_integers_are_coprime():
    assert gcd(10**40, 10**40 + 1) == 1


def test_consecutive_fibonacci_numbers():
    previous, current = 0, 1
    for _ in range(150):
        previous, current = current, previous + current
    assert gcd(current, previous) == 1
    assert gcd(previous * 12, current * 12) == 12


def test_result_is_int_for_large_input():
    result = gcd(3 * 10**25, 6 * 10**25)
    assert isinstance(result, int)
    assert result == 3 * 10**25


@pytest.mark.parametrize("a", range(0, 31))
def test_small_values_match_brute_force(a):
    for b in range(0, 31):
        if a == 0 and b == 0:
            expected = 0
        else:
            expected = max(
                d
                for d in range(1, max(a, b) + 1)
                if a % d == 0 and b % d == 0
            )
        assert gcd(a, b) == expected, (a, b)


@pytest.mark.parametrize(
    "a, b",
    [(123456, 7890), (999999, 333), (2**61 - 1, 2**31 - 1), (600851475143, 6857)],
)
def test_matches_standard_library(a, b):
    assert gcd(a, b) == math.gcd(a, b)
