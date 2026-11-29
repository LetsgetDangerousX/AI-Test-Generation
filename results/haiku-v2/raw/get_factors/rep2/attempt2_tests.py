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


# ---------------------------------------------------------------------------
# Spec examples and known factorizations
# ---------------------------------------------------------------------------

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
        (18, [2, 3, 3]),
        (20, [2, 2, 5]),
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
        (1008982847, [1009, 999983]),
        (254803968, [2] * 20 + [3] * 5),
    ],
)
def test_known_factorizations(n, expected):
    assert get_factors(n) == expected


# ---------------------------------------------------------------------------
# Base case and boundaries
# ---------------------------------------------------------------------------

def test_one_returns_empty_list():
    assert get_factors(1) == []


def test_smallest_prime_two():
    assert get_factors(2) == [2]


def test_smallest_composite_four_includes_root_divisor():
    # int(sqrt(4)) + 1 == 3, so divisor 2 must be tried.
    assert get_factors(4) == [2, 2]


@pytest.mark.parametrize("n, expected", [(9, [3, 3]), (25, [5, 5]), (49, [7, 7]), (121, [11, 11])])
def test_perfect_square_of_prime_uses_root_divisor(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("n, expected", [(10, [2, 5]), (26, [2, 13]), (50, [2, 5, 5]), (2 * 997, [2, 997])])
def test_prime_times_two_handles_large_cofactor(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("n", [5, 7, 11, 13, 17, 19, 23, 29, 31, 9973])
def test_prime_returns_single_element(n):
    assert get_factors(n) == [n]


@pytest.mark.parametrize("n", [1000000007, 1000003, 2147483647])
def test_large_prime_returns_single_element(n):
    assert get_factors(n) == [n]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 101, 997])
def test_prime_squared_returns_pair(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("p", [2, 3, 5, 7, 11])
def test_prime_cubed_returns_triple(p):
    assert get_factors(p ** 3) == [p, p, p]


@pytest.mark.parametrize("k", [1, 2, 3, 10, 20, 30, 62])
def test_power_of_two(k):
    assert get_factors(2 ** k) == [2] * k


@pytest.mark.parametrize("k", [1, 2, 3, 5, 8, 12])
def test_power_of_three(k):
    assert get_factors(3 ** k) == [3] * k


@pytest.mark.parametrize("k", [1, 2, 4, 8])
def test_power_of_five(k):
    assert get_factors(5 ** k) == [5] * k


@pytest.mark.parametrize(
    "p, q, expected",
    [
        (2, 3, [2, 3]),
        (2, 997, [2, 997]),
        (3, 5, [3, 5]),
        (991, 997, [991, 997]),
        (101, 103, [101, 103]),
        (999983, 1009, [1009, 999983]),
    ],
)
def test_product_of_two_distinct_primes(p, q, expected):
    assert get_factors(p * q) == expected


@pytest.mark.parametrize(
    "n, expected",
    [
        (2 * 3 * 5 * 7, [2, 3, 5, 7]),
        (2 * 2 * 3 * 3 * 5 * 5, [2, 2, 3, 3, 5, 5]),
        (11 * 11 * 11, [11, 11, 11]),
        (2 * 2 * 2 * 3 * 3 * 3, [2, 2, 2, 3, 3, 3]),
    ],
)
def test_mixed_multiplicities(n, expected):
    assert get_factors(n) == expected


# ---------------------------------------------------------------------------
# Exhaustive property checks over a moderate range
# ---------------------------------------------------------------------------

def test_matches_reference_for_all_small_values():
    for n in range(1, 501):
        assert get_factors(n) == _reference_factors(n), f"mismatch at n={n}"


def test_product_of_factors_equals_n_for_small_values():
    for n in range(1, 501):
        assert math.prod(get_factors(n)) == n, f"product mismatch at n={n}"


def test_all_factors_are_prime_for_small_values():
    for n in range(1, 501):
        for f in get_factors(n):
            assert _is_prime(f), f"non-prime factor {f} of n={n}"


def test_factors_sorted_ascending_for_small_values():
    for n in range(1, 501):
        factors = get_factors(n)
        assert factors == sorted(factors), f"unsorted factors for n={n}"


def test_factor_count_equals_big_omega_for_small_values():
    # Number of factors with multiplicity must equal the sum of exponents.
    for n in range(2, 301):
        m = n
        count = 0
        d = 2
        while d * d <= m:
            while m % d == 0:
                m //= d
                count += 1
            d += 1
        if m > 1:
            count += 1
        assert len(get_factors(n)) == count, f"count mismatch at n={n}"


# ---------------------------------------------------------------------------
# Deep recursion and output contract
# ---------------------------------------------------------------------------

def test_deep_recursion_on_large_power_of_two():
    # 2**200 has 200 factors; recursion depth must not be a problem.
    assert get_factors(2 ** 200) == [2] * 200


def test_return_type_is_list_of_ints():
    result = get_factors(360)
    assert isinstance(result, list)
    assert all(type(x) is int for x in result)


def test_repeated_calls_return_independent_lists():
    first = get_factors(12)
    first.append(999)
    assert get_factors(12) == [2, 2, 3]


def test_repeated_calls_are_deterministic():
    assert get_factors(30030) == get_factors(30030) == [2, 3, 5, 7, 11, 13]


def test_one_has_no_factors_even_when_called_repeatedly():
    assert get_factors(1) == []
    assert get_factors(1) == []
    assert get_factors(1) == []
