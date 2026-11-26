import math
import random

import pytest

from get_factors import get_factors


def reference_factors(m):
    """Independent iterative oracle for prime factorization (for m >= 1)."""
    result = []
    d = 2
    while d * d <= m:
        while m % d == 0:
            result.append(d)
            m //= d
        d += 1
    if m > 1:
        result.append(m)
    return result


def is_prime(p):
    if p < 2:
        return False
    d = 2
    while d * d <= p:
        if p % d == 0:
            return False
        d += 1
    return True


# --- Spec examples -----------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (1, []),
        (2, [2]),
        (3, [3]),
        (4, [2, 2]),
        (100, [2, 2, 5, 5]),
        (101, [101]),
    ],
)
def test_spec_examples(n, expected):
    assert get_factors(n) == expected


def test_one_returns_empty_list():
    assert get_factors(1) == []


def test_one_returns_list_type():
    assert isinstance(get_factors(1), list)


# --- Primes ------------------------------------------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 97, 101, 997, 7919])
def test_prime_returns_itself(p):
    assert get_factors(p) == [p]


def test_large_prime_1000003():
    assert get_factors(1000003) == [1000003]


def test_mersenne_prime_2_31_minus_1():
    assert get_factors(2**31 - 1) == [2147483647]


# --- Perfect squares of primes (sqrt boundary) -------------------------------

@pytest.mark.parametrize("p", [2, 3, 5, 7, 11, 13, 19, 31])
def test_square_of_prime(p):
    assert get_factors(p * p) == [p, p]


def test_square_of_large_prime_boundary():
    p = 999983
    assert get_factors(p * p) == [p, p]


def test_square_of_two_primes_near_sqrt():
    # 10007 and 10009 are both prime; their product is close to a perfect square
    assert get_factors(10007 * 10009) == [10007, 10009]


# --- Prime powers ------------------------------------------------------------

@pytest.mark.parametrize(
    "p, k",
    [(2, 3), (2, 10), (3, 5), (5, 4), (7, 3)],
)
def test_prime_power(p, k):
    assert get_factors(p**k) == [p] * k


def test_large_power_of_two():
    assert get_factors(2**20) == [2] * 20


def test_deep_recursion_power_of_two():
    # Exercises moderately deep recursion without exceeding default limits
    assert get_factors(2**200) == [2] * 200


# --- Composites with distinct and mixed primes -------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (6, [2, 3]),
        (12, [2, 2, 3]),
        (30, [2, 3, 5]),
        (84, [2, 2, 3, 7]),
        (210, [2, 3, 5, 7]),
        (360, [2, 2, 2, 3, 3, 5]),
        (1001, [7, 11, 13]),
        (2**5 * 3**3, [2, 2, 2, 2, 2, 3, 3, 3]),
    ],
)
def test_composite_factorization(n, expected):
    assert get_factors(n) == expected


def test_large_semiprime():
    # 1009 and 999983 are both prime
    assert get_factors(1009 * 999983) == [1009, 999983]


def test_multiplicities_preserved():
    n = 2**4 * 3**2 * 5**3 * 7
    result = get_factors(n)
    assert result.count(2) == 4
    assert result.count(3) == 2
    assert result.count(5) == 3
    assert result.count(7) == 1
    assert len(result) == 10


# --- Structural properties (single tests looping over ranges) ----------------

def test_product_of_factors_equals_n_for_1_to_300():
    for n in range(1, 300):
        factors = get_factors(n)
        assert math.prod(factors) == n, f"product mismatch for n={n}: {factors}"


def test_all_factors_are_prime_for_2_to_300():
    for n in range(2, 300):
        for f in get_factors(n):
            assert is_prime(f), f"{f} is not prime (factors of {n})"


def test_factors_are_sorted_for_1_to_300():
    for n in range(1, 300):
        factors = get_factors(n)
        assert factors == sorted(factors), f"unsorted for n={n}: {factors}"


def test_matches_reference_oracle_for_1_to_500():
    for n in range(1, 500):
        assert get_factors(n) == reference_factors(n), f"mismatch at n={n}"


def test_matches_reference_oracle_fixed_seed_samples():
    rng = random.Random(20240601)
    for _ in range(200):
        n = rng.randint(1, 10**6)
        assert get_factors(n) == reference_factors(n), f"mismatch at n={n}"


def test_matches_reference_oracle_products_of_small_primes():
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    rng = random.Random(777)
    for _ in range(150):
        k = rng.randint(1, 5)
        n = 1
        for _ in range(k):
            n *= rng.choice(primes)
        assert get_factors(n) == reference_factors(n), f"mismatch at n={n}"


def test_elements_are_exact_ints():
    for n in (2, 12, 360, 1009 * 999983):
        for f in get_factors(n):
            assert type(f) is int, f"{f!r} is not exactly int for n={n}"


def test_no_factor_equal_to_one():
    for n in range(2, 200):
        assert 1 not in get_factors(n), f"1 appeared in factors of {n}"


def test_returns_list_for_composite():
    result = get_factors(84)
    assert isinstance(result, list)
    assert result == [2, 2, 3, 7]


# --- Error conditions (outside stated precondition types) --------------------

@pytest.mark.parametrize("bad", ["12", None, [12]])
def test_non_numeric_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        get_factors(bad)


@pytest.mark.parametrize("bad", [-1, -12])
def test_negative_input_raises_type_error(bad):
    # n ** 0.5 is complex for negative n, and int(complex) raises TypeError
    with pytest.raises(TypeError):
        get_factors(bad)
