import math
import random

import pytest

from gcd import gcd


def test_spec_example():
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
def test_common_cases(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize(
    "a, b",
    [(2, 3), (8, 9), (17, 13), (35, 64), (101, 103), (14, 15)],
)
def test_coprime_numbers_return_one(a, b):
    assert gcd(a, b) == 1


@pytest.mark.parametrize("n", [1, 2, 7, 100, 999983])
def test_equal_arguments(n):
    assert gcd(n, n) == n


@pytest.mark.parametrize("n", [1, 2, 7, 100, 10**18])
def test_second_argument_zero(n):
    assert gcd(n, 0) == n


@pytest.mark.parametrize("n", [1, 2, 7, 100, 10**18])
def test_first_argument_zero(n):
    assert gcd(0, n) == n


def test_both_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("n", [1, 2, 17, 1000000])
def test_one_with_any_number(n):
    assert gcd(1, n) == 1
    assert gcd(n, 1) == 1


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (7, 49, 7),
        (49, 7, 7),
        (5, 100, 5),
        (100, 5, 5),
        (2, 4, 2),
        (4, 2, 2),
    ],
)
def test_one_divides_the_other(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (64, 48, 16),
        (1024, 4096, 1024),
        (81, 27, 27),
        (2**5 * 3**2, 2**3 * 3**4, 72),
    ],
)
def test_repeated_prime_factors(a, b, expected):
    assert gcd(a, b) == expected


def test_large_common_factor():
    factor = 10**30 + 57
    assert gcd(factor * 14, factor * 15) == factor


def test_very_large_powers_of_two():
    assert gcd(2**200, 2**150) == 2**150


def test_consecutive_fibonacci_numbers():
    a, b = 0, 1
    for _ in range(200):
        a, b = b, a + b
    assert gcd(b, a) == 1


def test_result_is_int():
    result = gcd(35, 21)
    assert type(result) is int


def test_exhaustive_small_values():
    for a in range(60):
        for b in range(60):
            assert gcd(a, b) == math.gcd(a, b), (a, b)


def test_seeded_random_values():
    rng = random.Random(12345)
    for _ in range(500):
        a = rng.randint(0, 10**12)
        b = rng.randint(0, 10**12)
        assert gcd(a, b) == math.gcd(a, b), (a, b)


@pytest.mark.parametrize("args", [(), (1,), (1, 2, 3)])
def test_wrong_number_of_arguments(args):
    with pytest.raises(TypeError):
        gcd(*args)
