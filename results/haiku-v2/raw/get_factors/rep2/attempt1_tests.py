import math

import pytest

from get_factors import get_factors


def _is_prime(k):
    if k < 2:
        return False
    i = 2
    while i * i <= k:
        if k % i == 0:
            return False
        i += 1
    return True


def _reference_factors(n):
    result = []
    m = n
    d = 2
    while d * d <= m:
        while m % d == 0:
            result.append(d)
            m //= d
        d += 1
    if m > 1:
        result.append(m)
    return result


@pytest.mark.parametrize(
    "n, expected",
    [
        (1, []),
        (2, [2]),
        (3, [3]),
        (4, [2, 2]),
        (6, [2, 3]),
        (8, [2, 2, 2]),
        (9, [3, 3]),
        (12, [2, 2, 3]),
        (16, [2, 2, 2, 2]),
        (25, [5, 5]),
        (27, [3, 3, 3]),
        (47, [47]),
        (49, [7, 7]),
        (97, [97]),
        (100, [2, 2, 5, 5]),
        (101, [101]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1994, [2, 997]),
        (15015, [3, 5, 7, 11, 13]),
        (30030, [2, 3, 5, 7, 11, 13]),
        (82944, [2] * 10 + [3] * 4),
        (988027, [991, 997]),
        (994009, [997, 997]),
        (1000003, [1000003]),
    ],
)
def test_known_factorizations(n, expected):
    assert get_factors(n) == expected


def test_one_returns_empty_list():
    assert get_factors(1) == []


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 9973])
def test_prime_returns_single_element(p):
    assert get_factors(p) == [p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13])
def test_prime_squared_returns_pair(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11])
def test_prime_cubed_returns_triple(p):
    assert get_factors(p ** 3) == [p, p, p]


@pytest.mark.parametrize("k", [1, 2, 3, 5, 10, 20, 30])
def test_power_of_two(k):
    assert get_factors(2 ** k) == [2] * k


@pytest.mark.parametrize("k", [1, 2, 3, 4, 5])
def test_power_of_three(k):
    assert get_factors(3 ** k) == [3] * k


@pytest.mark.parametrize(
    "p, q, expected",
    [
        (2, 3, [2, 3]),
        (2, 997, [2, 997]),
        (3, 5, [3, 5]),
        (991, 997, [991, 997]),
        (101, 103, [101, 103]),
    ],
)
def test_product_of_two_distinct_primes(p, q, expected):
    assert get_factors(p * q) == expected


@pytest.mark.parametrize("n", range(1, 301))
def test_product_of_factors_equals_n(n):
    assert math.prod(get_factors(n)) == n


@pytest.mark.parametrize("n", range(1, 301))
def test_all_factors_are_prime(n):
    assert all(_is_prime(f) for f in get_factors(n))


@pytest.mark.parametrize("n", range(1, 301))
def test_factors_sorted_ascending(n):
    factors = get_factors(n)
    assert factors == sorted(factors)


@pytest.mark.parametrize("n", range(2, 301))
def test_matches_reference_trial_division(n):
    assert get_factors(n) == _reference_factors(n)


@pytest.mark.parametrize("n", [2 * 3 * 5 * 7, 2 * 2 * 3 * 3 * 5 * 5, 11 * 11 * 11])
def test_mixed_composites_have_expected_multiplicities(n):
    factors = get_factors(n)
    assert factors == _reference_factors(n)
    assert math.prod(factors) == n


def test_return_type_is_list_of_ints():
    result = get_factors(360)
    assert isinstance(result, list)
    assert all(type(x) is int for x in result)


def test_repeated_calls_return_independent_lists():
    first = get_factors(12)
    first.append(999)
    assert get_factors(12) == [2, 2, 3]


def test_one_has_no_factors_even_when_called_repeatedly():
    assert get_factors(1) == []
    assert get_factors(1) == []
