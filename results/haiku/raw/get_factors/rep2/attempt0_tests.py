import math

import pytest

from get_factors import get_factors


def _is_prime(k):
    """Reference primality check used to validate factors in property tests."""
    if k < 2:
        return False
    for d in range(2, math.isqrt(k) + 1):
        if k % d == 0:
            return False
    return True


def _product(values):
    result = 1
    for v in values:
        result *= v
    return result


# ---------------------------------------------------------------------------
# Spec examples
# ---------------------------------------------------------------------------

def test_spec_example_one_gives_empty_list():
    assert get_factors(1) == []


def test_spec_example_100():
    assert get_factors(100) == [2, 2, 5, 5]


def test_spec_example_101_is_prime():
    assert get_factors(101) == [101]


# ---------------------------------------------------------------------------
# Boundary values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n, expected", [
    (1, []),
    (2, [2]),
    (3, [3]),
    (4, [2, 2]),
    (5, [5]),
])
def test_smallest_boundary_values(n, expected):
    assert get_factors(n) == expected


def test_result_is_a_list_not_a_tuple_or_generator():
    result = get_factors(12)
    assert isinstance(result, list)


def test_one_returns_fresh_list_each_call():
    first = get_factors(1)
    first.append(99)
    assert get_factors(1) == []


# ---------------------------------------------------------------------------
# Primes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47])
def test_small_primes_return_themselves(p):
    assert get_factors(p) == [p]


@pytest.mark.parametrize("p", [101, 997, 7919, 104729])
def test_larger_primes_return_themselves(p):
    assert get_factors(p) == [p]


def test_largest_prime_below_one_million():
    assert get_factors(999983) == [999983]


def test_mersenne_prime_2_pow_31_minus_1():
    assert get_factors(2**31 - 1) == [2147483647]


def test_prime_1_000_000_007():
    assert get_factors(1000000007) == [1000000007]


# ---------------------------------------------------------------------------
# Composite numbers with exact expected output
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n, expected", [
    (6, [2, 3]),
    (8, [2, 2, 2]),
    (9, [3, 3]),
    (10, [2, 5]),
    (12, [2, 2, 3]),
    (15, [3, 5]),
    (18, [2, 3, 3]),
    (30, [2, 3, 5]),
    (49, [7, 7]),
    (121, [11, 11]),
    (360, [2, 2, 2, 3, 3, 5]),
    (1001, [7, 11, 13]),
    (1024, [2] * 10),
    (65536, [2] * 16),
])
def test_composites_exact_factors(n, expected):
    assert get_factors(n) == expected


def test_prime_squared_repeats_prime():
    assert get_factors(10007 * 10007) == [10007, 10007]


def test_prime_cubed_repeats_prime():
    assert get_factors(3**18) == [3] * 18


def test_power_of_two_large_exponent():
    assert get_factors(2**40) == [2] * 40


def test_power_of_two_very_large_exponent():
    assert get_factors(2**100) == [2] * 100


def test_two_large_distinct_primes():
    # 997 and 999983 are both prime; their product must split back exactly.
    n = 997 * 999983
    assert get_factors(n) == [997, 999983]


def test_mixed_prime_powers():
    n = 2**5 * 3**3 * 5**2
    assert get_factors(n) == [2] * 5 + [3] * 3 + [5] * 2


def test_repeated_factor_count_is_exact():
    result = get_factors(8)
    assert result.count(2) == 3
    assert len(result) == 3


def test_square_of_prime_not_mistaken_for_single_factor():
    # Guards against loops whose upper bound excludes sqrt(n).
    assert get_factors(4) == [2, 2]
    assert get_factors(25) == [5, 5]


def test_product_of_smallest_prime_and_square_of_next():
    assert get_factors(2 * 3 * 3) == [2, 3, 3]


# ---------------------------------------------------------------------------
# Ordering and element types
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [360, 1001, 2**20, 9699690, 123456])
def test_factors_are_sorted_ascending(n):
    result = get_factors(n)
    assert result == sorted(result)


def test_all_elements_are_ints():
    result = get_factors(360)
    assert all(type(x) is int for x in result)


# ---------------------------------------------------------------------------
# Property-style checks over a deterministic range
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", range(2, 301))
def test_factors_are_primes_and_multiply_back_to_n(n):
    result = get_factors(n)
    assert all(_is_prime(f) for f in result), f"non-prime factor in {result} for n={n}"
    assert _product(result) == n, f"product of {result} != {n}"


@pytest.mark.parametrize("n", range(2, 301))
def test_factors_are_nondecreasing(n):
    result = get_factors(n)
    assert all(a <= b for a, b in zip(result, result[1:])), f"unsorted: {result} for n={n}"


@pytest.mark.parametrize("n", range(2, 301))
def test_factorization_is_deterministic(n):
    assert get_factors(n) == get_factors(n)


def test_exhaustive_small_values_match_reference():
    def reference(n):
        out = []
        d = 2
        while d * d <= n:
            while n % d == 0:
                out.append(d)
                n //= d
            d += 1
        if n > 1:
            out.append(n)
        return out

    for n in range(1, 500):
        expected = [] if n == 1 else reference(n)
        assert get_factors(n) == expected, f"mismatch at n={n}"
