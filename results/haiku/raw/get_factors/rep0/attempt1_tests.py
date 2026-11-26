import math

import pytest

from get_factors import get_factors


def _is_prime(k):
    """Reference primality test, independent of the code under test."""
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


def _reference_factors(n):
    """Independent trial-division factorization used as an oracle."""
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

def test_one_returns_list_instance():
    result = get_factors(1)
    assert result == []
    assert isinstance(result, list)


def test_two_smallest_prime():
    assert get_factors(2) == [2]


def test_three_smallest_odd_prime():
    assert get_factors(3) == [3]


def test_four_smallest_composite_square():
    assert get_factors(4) == [2, 2]


def test_five_is_prime_above_sqrt_boundary():
    # sqrt(5) ~ 2.23, so the loop range is {2}; 5 must still come back.
    assert get_factors(5) == [5]


def test_eight_only_factor_is_two_thrice():
    assert get_factors(8) == [2, 2, 2]


def test_returns_list_of_ints():
    result = get_factors(360)
    assert isinstance(result, list)
    assert all(type(x) is int for x in result)


# ---------------------------------------------------------------------------
# Primes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 997, 1009, 7919])
def test_primes_return_themselves(p):
    assert get_factors(p) == [p]


@pytest.mark.parametrize("p", [65537, 1000003, 2147483647])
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
        (169, [13, 13]),
        (1024, [2] * 10),
        (3 ** 7, [3] * 7),
    ],
)
def test_prime_powers(n, expected):
    assert get_factors(n) == expected


def test_square_of_large_prime_hits_sqrt_bound():
    # 999983 is prime; for n = p*p the loop must reach i = p.
    assert get_factors(999983 ** 2) == [999983, 999983]


def test_large_power_of_two():
    assert get_factors(2 ** 30) == [2] * 30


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
        (96, [2, 2, 2, 2, 2, 3]),
        (99, [3, 3, 11]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (30030, [2, 3, 5, 7, 11, 13]),
    ],
)
def test_composites_exact_factors(n, expected):
    assert get_factors(n) == expected


def test_repetition_is_preserved_not_deduplicated():
    assert get_factors(2 ** 5 * 3) == [2, 2, 2, 2, 2, 3]


def test_output_is_sorted_ascending():
    result = get_factors(2 * 2 * 3 * 5 * 5 * 7 * 11)
    assert result == sorted(result)


def test_large_semiprime_with_prime_factors_as_expected():
    # 3 * 1000003 = 3000009; both factors are prime.
    assert get_factors(3 * 1000003) == [3, 1000003]


def test_product_of_two_mid_sized_primes():
    # 7919 and 1009 are both prime.
    assert get_factors(7919 * 1009) == [1009, 7919]


# ---------------------------------------------------------------------------
# Structural properties over deterministic ranges (no randomness)
# ---------------------------------------------------------------------------

def test_all_factors_are_prime_for_small_range():
    for n in range(2, 2001):
        for f in get_factors(n):
            assert _is_prime(f), f"{f} is not prime (n={n})"


def test_factors_multiply_back_to_n_for_small_range():
    for n in range(1, 2001):
        assert _product(get_factors(n)) == n, f"product mismatch for n={n}"


def test_factors_are_nondecreasing_for_small_range():
    for n in range(1, 2001):
        result = get_factors(n)
        assert result == sorted(result), f"not sorted for n={n}"


def test_matches_reference_factorization_for_small_range():
    for n in range(1, 2001):
        assert get_factors(n) == _reference_factors(n), f"mismatch for n={n}"


def test_first_factor_is_smallest_prime_divisor():
    for n in range(2, 501):
        smallest = next(d for d in range(2, n + 1) if n % d == 0)
        assert get_factors(n)[0] == smallest, f"wrong smallest factor for n={n}"


def test_last_factor_is_largest_prime_factor():
    for n in range(2, 501):
        assert get_factors(n)[-1] == _reference_factors(n)[-1], f"n={n}"


# ---------------------------------------------------------------------------
# Hidden-state / side-effect checks
# ---------------------------------------------------------------------------

def test_repeated_calls_give_identical_output():
    for n in (1, 2, 12, 360, 1001, 2 ** 20):
        assert get_factors(n) == get_factors(n)


def test_independent_calls_do_not_share_state():
    first = get_factors(12)
    second = get_factors(12)
    first.append(999)
    assert get_factors(12) == [2, 2, 3]
    assert second == [2, 2, 3]


def test_returned_list_is_new_object_each_call_for_one():
    a = get_factors(1)
    b = get_factors(1)
    assert a == [] and b == []
    assert a is not b
    a.append(42)
    assert get_factors(1) == []


def test_call_order_does_not_affect_results():
    before = get_factors(360)
    get_factors(97)
    get_factors(1001)
    after = get_factors(360)
    assert before == after == [2, 2, 2, 3, 3, 5]
