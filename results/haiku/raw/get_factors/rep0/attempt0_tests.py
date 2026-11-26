import math

import pytest

from get_factors import get_factors


def _is_prime(k):
    """Reference primality test (independent of the code under test)."""
    if k < 2:
        return False
    if k < 4:
        return True
    if k % 2 == 0:
        return False
    limit = math.isqrt(k)
    d = 3
    while d <= limit:
        if k % d == 0:
            return False
        d += 2
    return True


def _product(values):
    result = 1
    for v in values:
        result *= v
    return result


# ---------------------------------------------------------------------------
# Spec examples
# ---------------------------------------------------------------------------

def test_spec_example_one_returns_empty_list():
    assert get_factors(1) == []


def test_spec_example_100():
    assert get_factors(100) == [2, 2, 5, 5]


def test_spec_example_101_is_prime():
    assert get_factors(101) == [101]


# ---------------------------------------------------------------------------
# Boundary values
# ---------------------------------------------------------------------------

def test_one_is_boundary_and_returns_empty_list():
    result = get_factors(1)
    assert result == []
    assert isinstance(result, list)


def test_two_smallest_prime():
    assert get_factors(2) == [2]


def test_three_smallest_odd_prime():
    assert get_factors(3) == [3]


def test_four_smallest_composite_square():
    assert get_factors(4) == [2, 2]


def test_returns_list_of_ints():
    result = get_factors(360)
    assert isinstance(result, list)
    assert all(type(x) is int for x in result)


# ---------------------------------------------------------------------------
# Primes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 997, 7919])
def test_primes_return_themselves(p):
    assert get_factors(p) == [p]


@pytest.mark.parametrize("p", [1009, 65537, 1000003, 2147483647])
def test_larger_primes_return_themselves(p):
    assert get_factors(p) == [p]


# ---------------------------------------------------------------------------
# Prime powers and repeated factors
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (8, [2, 2, 2]),
        (9, [3, 3]),
        (16, [2, 2, 2, 2]),
        (25, [5, 5]),
        (27, [3, 3, 3]),
        (32, [2, 2, 2, 2, 2]),
        (49, [7, 7]),
        (121, [11, 11]),
        (1024, [2] * 10),
        (3 ** 7, [3] * 7),
    ],
)
def test_prime_powers(n, expected):
    assert get_factors(n) == expected


def test_square_of_large_prime():
    # 999983 is prime; its square exercises the sqrt bound at the boundary.
    assert get_factors(999983 ** 2) == [999983, 999983]


def test_prime_squared_boundary_square_root_included():
    # For n = p*p the loop must reach i = p (the upper bound is inclusive).
    assert get_factors(13 * 13) == [13, 13]


# ---------------------------------------------------------------------------
# Composites with distinct primes and mixed multiplicities
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (6, [2, 3]),
        (10, [2, 5]),
        (12, [2, 2, 3]),
        (15, [3, 5]),
        (18, [2, 3, 3]),
        (20, [2, 2, 5]),
        (21, [3, 7]),
        (30, [2, 3, 5]),
        (36, [2, 2, 3, 3]),
        (45, [3, 3, 5]),
        (60, [2, 2, 3, 5]),
        (72, [2, 2, 2, 3, 3]),
        (84, [2, 2, 3, 7]),
        (99, [3, 3, 11]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (2 * 3 * 5 * 7 * 11 * 13, [2, 3, 5, 7, 11, 13]),
    ],
)
def test_composites_exact_factors(n, expected):
    assert get_factors(n) == expected


def test_output_is_sorted_ascending():
    result = get_factors(2 * 2 * 3 * 5 * 5 * 7 * 11)
    assert result == sorted(result)


def test_repetition_is_preserved_not_deduplicated():
    assert get_factors(2 ** 5 * 3) == [2, 2, 2, 2, 2, 3]


def test_large_power_of_two():
    assert get_factors(2 ** 30) == [2] * 30


def test_large_semiprime_factors_are_correct():
    # 1000003 * 3 = 3000009; both are prime.
    assert get_factors(3 * 1000003) == [3, 1000003]


# ---------------------------------------------------------------------------
# Property-based checks over a deterministic range (no randomness)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", range(2, 301))
def test_all_factors_are_prime(n):
    for f in get_factors(n):
        assert _is_prime(f), f"{f} is not prime (n={n})"


@pytest.mark.parametrize("n", range(1, 301))
def test_factors_multiply_back_to_n(n):
    assert _product(get_factors(n)) == n


@pytest.mark.parametrize("n", range(1, 301))
def test_factors_are_nondecreasing(n):
    result = get_factors(n)
    assert result == sorted(result)


@pytest.mark.parametrize("n", range(1, 301))
def test_factorization_is_unique_per_n(n):
    # Calling twice must give identical output (no hidden state).
    assert get_factors(n) == get_factors(n)


# ---------------------------------------------------------------------------
# Hidden-state / side-effect checks
# ---------------------------------------------------------------------------

def test_independent_calls_do_not_share_state():
    first = get_factors(12)
    second = get_factors(12)
    first.append(999)
    assert get_factors(12) == [2, 2, 3]
    assert second == [2, 2, 3]


def test_returned_list_is_new_object_each_call():
    a = get_factors(1)
    b = get_factors(1)
    assert a == [] and b == []
    a.append(42)
    assert get_factors(1) == []


def test_call_order_does_not_affect_results():
    before = get_factors(360)
    get_factors(97)
    get_factors(1001)
    after = get_factors(360)
    assert before == after == [2, 2, 2, 3, 3, 5]
