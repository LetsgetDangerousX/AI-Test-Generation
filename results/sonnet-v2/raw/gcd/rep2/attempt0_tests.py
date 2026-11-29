import math
import random

import pytest

from gcd import gcd


def test_docstring_example():
    assert gcd(35, 21) == 7


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (21, 35, 7),
        (48, 18, 6),
        (18, 48, 6),
        (54, 24, 6),
        (1071, 462, 21),
        (270, 192, 6),
        (100, 75, 25),
        (12, 8, 4),
        (8, 12, 4),
        (462, 1071, 21),
    ],
)
def test_common_cases(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("n", [1, 2, 7, 100, 123456789])
def test_second_argument_zero_returns_first(n):
    assert gcd(n, 0) == n


@pytest.mark.parametrize("n", [1, 2, 7, 100, 123456789])
def test_first_argument_zero_returns_second(n):
    assert gcd(0, n) == n


def test_both_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("n", [1, 2, 13, 100, 99991])
def test_equal_arguments(n):
    assert gcd(n, n) == n


@pytest.mark.parametrize("n", [0, 1, 2, 17, 1000])
def test_one_as_second_argument(n):
    assert gcd(n, 1) == 1


@pytest.mark.parametrize("n", [0, 1, 2, 17, 1000])
def test_one_as_first_argument(n):
    assert gcd(1, n) == 1


@pytest.mark.parametrize(
    "a, b",
    [(2, 3), (3, 2), (8, 9), (35, 64), (17, 13), (101, 103), (14, 15)],
)
def test_coprime_arguments(a, b):
    assert gcd(a, b) == 1


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (5, 25, 5),
        (25, 5, 5),
        (7, 49, 7),
        (1000, 10, 10),
        (6, 3, 3),
        (3, 6, 3),
    ],
)
def test_one_divides_the_other(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (64, 48, 16),
        (1024, 4096, 1024),
        (36, 60, 12),
        (180, 168, 12),
    ],
)
def test_greatest_divisor_with_repeated_prime_factors(a, b, expected):
    assert gcd(a, b) == expected


def test_large_integers_are_exact():
    factor = 10**30 + 57
    assert gcd(factor * 35, factor * 21) == factor * 7


def test_very_large_power_of_two():
    assert gcd(2**200, 2**150 * 3) == 2**150


def test_large_difference_in_magnitude():
    assert gcd(10**18, 2) == 2


def test_consecutive_fibonacci_numbers_are_coprime():
    previous, current = 0, 1
    for _ in range(200):
        previous, current = current, previous + current
    assert gcd(current, previous) == 1


def test_result_is_int():
    result = gcd(35, 21)
    assert type(result) is int


def test_exhaustive_small_values_match_definition():
    for a in range(0, 61):
        for b in range(0, 61):
            if a == 0 and b == 0:
                expected = 0
            else:
                expected = max(
                    d
                    for d in range(1, max(a, b) + 1)
                    if a % d == 0 and b % d == 0
                )
            assert gcd(a, b) == expected, (a, b)


def test_seeded_random_values_match_math_gcd():
    rng = random.Random(12345)
    for _ in range(500):
        factor = rng.randint(1, 10**6)
        a = factor * rng.randint(0, 10**9)
        b = factor * rng.randint(0, 10**9)
        assert gcd(a, b) == math.gcd(a, b), (a, b)
