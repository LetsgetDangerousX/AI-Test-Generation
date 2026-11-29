import pytest

from get_factors import get_factors


def is_prime(k):
    """Independent primality check used to validate outputs."""
    if k < 2:
        return False
    d = 2
    while d * d <= k:
        if k % d == 0:
            return False
        d += 1
    return True


def reference_factors(n):
    """Independent iterative trial-division reference implementation."""
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors


def product(values):
    result = 1
    for v in values:
        result *= v
    return result


# ---------------------------------------------------------------------------
# Specification examples
# ---------------------------------------------------------------------------

def test_spec_example_one_is_empty():
    assert get_factors(1) == []


def test_spec_example_100():
    assert get_factors(100) == [2, 2, 5, 5]


def test_spec_example_101_is_prime():
    assert get_factors(101) == [101]


# ---------------------------------------------------------------------------
# Boundary values
# ---------------------------------------------------------------------------

def test_smallest_input_one_returns_empty_list():
    assert get_factors(1) == []


def test_smallest_prime_two():
    assert get_factors(2) == [2]


def test_smallest_composite_four():
    assert get_factors(4) == [2, 2]


@pytest.mark.parametrize("n, expected", [
    (2, [2]),
    (3, [3]),
    (4, [2, 2]),
    (5, [5]),
    (6, [2, 3]),
    (8, [2, 2, 2]),
    (9, [3, 3]),
])
def test_very_small_inputs(n, expected):
    assert get_factors(n) == expected


# ---------------------------------------------------------------------------
# Primes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("p", [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
    53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 997,
])
def test_prime_returns_itself(p):
    assert get_factors(p) == [p]


def test_large_prime_returns_itself():
    assert get_factors(1000003) == [1000003]


def test_all_primes_below_500_return_themselves():
    primes = [k for k in range(2, 500) if is_prime(k)]
    for p in primes:
        assert get_factors(p) == [p], f"failed for prime {p}"


# ---------------------------------------------------------------------------
# Prime powers (repetition must be preserved)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 101, 997])
def test_prime_squared_repeats_factor(p):
    assert get_factors(p * p) == [p, p]


@pytest.mark.parametrize("n, expected", [
    (8, [2, 2, 2]),
    (27, [3, 3, 3]),
    (125, [5, 5, 5]),
    (343, [7, 7, 7]),
])
def test_prime_cubed_repeats_factor(n, expected):
    assert get_factors(n) == expected


@pytest.mark.parametrize("k", list(range(0, 41)))
def test_powers_of_two_repeat_two_k_times(k):
    assert get_factors(2 ** k) == [2] * k


@pytest.mark.parametrize("k", list(range(1, 13)))
def test_powers_of_three_repeat_three_k_times(k):
    assert get_factors(3 ** k) == [3] * k


# ---------------------------------------------------------------------------
# Composites with mixed factors
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n, expected", [
    (10, [2, 5]),
    (12, [2, 2, 3]),
    (15, [3, 5]),
    (18, [2, 3, 3]),
    (20, [2, 2, 5]),
    (21, [3, 7]),
    (60, [2, 2, 3, 5]),
    (100, [2, 2, 5, 5]),
    (360, [2, 2, 2, 3, 3, 5]),
    (1001, [7, 11, 13]),
    (8633, [89, 97]),
    (30030, [2, 3, 5, 7, 11, 13]),
    (1999966, [2, 999983]),
])
def test_composites_with_mixed_factors(n, expected):
    assert get_factors(n) == expected


def test_twice_a_large_prime():
    assert get_factors(2 * 999983) == [2, 999983]


# ---------------------------------------------------------------------------
# Output properties
# ---------------------------------------------------------------------------

def test_returns_list_type():
    assert isinstance(get_factors(360), list)


def test_all_elements_are_int():
    for n in (1, 2, 12, 360, 1001):
        assert all(type(f) is int for f in get_factors(n))


def test_output_is_sorted_ascending():
    for n in range(1, 1000):
        result = get_factors(n)
        assert result == sorted(result), f"not sorted for {n}"


def test_every_factor_is_prime():
    for n in range(2, 1000):
        for f in get_factors(n):
            assert is_prime(f), f"non-prime factor {f} for {n}"


def test_factors_multiply_back_to_input():
    for n in range(1, 1000):
        assert product(get_factors(n)) == n, f"bad product for {n}"


def test_matches_reference_for_range():
    for n in range(1, 2000):
        assert get_factors(n) == reference_factors(n), f"mismatch for {n}"


def test_returns_fresh_list_each_call():
    first = get_factors(12)
    first.append(99)
    assert get_factors(12) == [2, 2, 3]


def test_repeated_calls_are_deterministic():
    results = [get_factors(360) for _ in range(5)]
    assert all(r == [2, 2, 2, 3, 3, 5] for r in results)


# ---------------------------------------------------------------------------
# Ordering / no-duplicate-loss checks
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n, expected", [
    (2 * 3 * 5, [2, 3, 5]),
    (5 * 3 * 2 * 2, [2, 2, 3, 5]),
    (7 * 7 * 2, [2, 7, 7]),
    (11 * 2 * 11, [2, 11, 11]),
])
def test_factor_order_is_ascending_regardless_of_construction(n, expected):
    assert get_factors(n) == expected
