import math

import pytest

from get_factors import get_factors


@pytest.mark.parametrize(
    "n, expected",
    [
        (1, []),
        (100, [2, 2, 5, 5]),
        (101, [101]),
    ],
)
def test_specification_examples(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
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
        (15, [3, 5]),
        (16, [2, 2, 2, 2]),
        (18, [2, 3, 3]),
    ],
)
def test_small_values(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 7919, 104729])
def test_prime_returns_itself(p):
    assert get_factors(p) == [p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 7919])
def test_square_of_prime(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 101])
def test_cube_of_prime(p):
    assert get_factors(p ** 3) == [p, p, p]


@pytest.mark.parametrize(
    "n, expected",
    [
        (35, [5, 7]),
        (77, [7, 11]),
        (143, [11, 13]),
        (9797, [97, 101]),
        (2 * 7919, [2, 7919]),
        (3 * 104729, [3, 104729]),
    ],
)
def test_semiprimes(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
        (30, [2, 3, 5]),
        (60, [2, 2, 3, 5]),
        (210, [2, 3, 5, 7]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (30030, [2, 3, 5, 7, 11, 13]),
        (5040, [2, 2, 2, 2, 3, 3, 5, 7]),
        (999999, [3, 3, 3, 7, 11, 13, 37]),
    ],
)
def test_composites_with_several_factors(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("exponent", [1, 2, 10, 31, 50])
def test_powers_of_two(exponent):
    assert get_factors(2 ** exponent) == [2] * exponent


def test_large_power_of_three():
    assert get_factors(3 ** 25) == [3] * 25


@pytest.mark.parametrize("p", [999983, 1000003, 2147483647])
def test_large_prime(p):
    assert get_factors(p) == [p]


def test_square_of_large_prime():
    assert get_factors(999983 ** 2) == [999983, 999983]


@pytest.mark.parametrize("n", [2, 12, 97, 100, 1024, 30030])
def test_factors_are_ints(n):
    result = get_factors(n)
    assert all(type(factor) is int for factor in result)


@pytest.mark.parametrize("n", [1, 7, 12])
def test_returns_list(n):
    assert type(get_factors(n)) is list


@pytest.mark.parametrize("n", [1, 7, 12])
def test_mutating_result_does_not_affect_later_calls(n):
    first = get_factors(n)
    expected = list(first)
    first.append(999)
    assert get_factors(n) == expected


def _is_prime(k):
    return k >= 2 and all(k % d for d in range(2, math.isqrt(k) + 1))


@pytest.mark.parametrize("start", [1, 501, 1001, 1501])
def test_invariants_over_range(start):
    for n in range(start, start + 500):
        result = get_factors(n)
        assert math.prod(result) == n, n
        assert result == sorted(result), n
        assert all(_is_prime(factor) for factor in result), n
