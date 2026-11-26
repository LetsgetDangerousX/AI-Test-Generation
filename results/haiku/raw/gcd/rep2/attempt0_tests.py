import math
import random

import pytest

from gcd import gcd


# ---------- Known values (spec example and basic cases) ----------

def test_spec_example_35_21():
    assert gcd(35, 21) == 7


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (12, 8, 4),
        (48, 18, 6),
        (17, 5, 1),
        (100, 75, 25),
        (270, 192, 6),
        (1071, 462, 21),
        (7, 7, 7),
        (1, 1, 1),
        (2, 3, 1),
    ],
)
def test_known_gcd_values(a, b, expected):
    assert gcd(a, b) == expected


# ---------- Zero edge cases ----------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (0, 0, 0),
        (0, 1, 1),
        (1, 0, 1),
        (0, 5, 5),
        (5, 0, 5),
        (0, 123456, 123456),
        (123456, 0, 123456),
    ],
)
def test_zero_inputs(a, b, expected):
    assert gcd(a, b) == expected


def test_gcd_zero_zero_is_exactly_zero():
    result = gcd(0, 0)
    assert result == 0
    assert isinstance(result, int)


# ---------- Boundary values ----------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (1, 2, 1),
        (2, 1, 1),
        (1, 1, 1),
        (1, 1000000, 1),
        (1000000, 1, 1),
        (2, 2, 2),
        (4, 2, 2),
        (2, 4, 2),
        (3, 9, 3),
        (9, 3, 3),
    ],
)
def test_boundary_small_values(a, b, expected):
    assert gcd(a, b) == expected


def test_one_divides_everything():
    for n in range(0, 200):
        assert gcd(1, n) == 1
        assert gcd(n, 1) == 1


def test_identical_arguments_return_argument():
    for n in range(0, 200):
        assert gcd(n, n) == n


def test_multiple_relationship_returns_smaller():
    for k in range(1, 50):
        for m in range(1, 50):
            assert gcd(m, m * k) == m
            assert gcd(m * k, m) == m


# ---------- Result must be an int ----------

@pytest.mark.parametrize("a, b", [(35, 21), (0, 0), (0, 9), (9, 0), (2**80, 2**40)])
def test_result_is_int_type(a, b):
    result = gcd(a, b)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# ---------- Mathematical properties ----------

@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (17, 5), (0, 9), (100, 75)])
def test_commutativity(a, b):
    assert gcd(a, b) == gcd(b, a)


@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (270, 192), (1071, 462)])
def test_result_divides_both_arguments(a, b):
    g = gcd(a, b)
    assert g > 0
    assert a % g == 0
    assert b % g == 0


@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (270, 192), (1071, 462)])
def test_result_is_greatest_common_divisor_by_brute_force(a, b):
    g = gcd(a, b)
    best = max(d for d in range(1, max(a, b) + 1) if a % d == 0 and b % d == 0)
    assert g == best


def test_exhaustive_small_brute_force():
    for a in range(0, 40):
        for b in range(0, 40):
            if a == 0 and b == 0:
                assert gcd(a, b) == 0
                continue
            limit = max(a, b)
            expected = max(d for d in range(1, limit + 1) if a % d == 0 and b % d == 0)
            assert gcd(a, b) == expected, (a, b)


def test_gcd_with_linear_combination_property():
    # gcd(a, b) * lcm(a, b) == a * b for positive a, b
    for a in range(1, 60):
        for b in range(1, 60):
            g = gcd(a, b)
            lcm = a * b // g
            assert g * lcm == a * b, (a, b)


def test_gcd_of_multiples_scales():
    # gcd(k*a, k*b) == k * gcd(a, b)
    pairs = [(35, 21), (48, 18), (17, 5), (12, 8)]
    for k in range(1, 30):
        for a, b in pairs:
            assert gcd(k * a, k * b) == k * gcd(a, b)


def test_coprime_consecutive_fibonacci_numbers_return_one():
    fibs = [0, 1]
    while len(fibs) < 60:
        fibs.append(fibs[-1] + fibs[-2])
    for i in range(1, len(fibs) - 1):
        assert gcd(fibs[i], fibs[i + 1]) == 1, (fibs[i], fibs[i + 1])


def test_gcd_of_consecutive_integers_is_one():
    for n in range(1, 500):
        assert gcd(n, n + 1) == 1


def test_gcd_of_fibonacci_pairs_at_distance_two_is_fibonacci_of_difference():
    # gcd(F(n), F(n+2)) == 1 for all n, since gcd(F(n), F(n+2)) == gcd(F(n), F(n+1)) == 1
    fibs = [0, 1]
    while len(fibs) < 60:
        fibs.append(fibs[-1] + fibs[-2])
    for n in range(1, len(fibs) - 2):
        assert gcd(fibs[n], fibs[n + 2]) == 1


# ---------- Large values ----------

def test_large_powers_of_two():
    assert gcd(2**100, 2**60) == 2**60
    assert gcd(2**64, 2**63) == 2**63


def test_large_powers_of_primes():
    assert gcd(3**50, 3**40) == 3**40
    assert gcd(3**50, 2**40) == 1


def test_large_product_with_common_factor():
    p = 1_000_000_007
    q = 998_244_353
    assert gcd(p * q, p * 12) == p * gcd(q, 12)
    assert gcd(p * q, q) == q


def test_large_values_match_stdlib_oracle_seeded():
    rng = random.Random(20240601)
    for _ in range(500):
        a = rng.randint(0, 10**18)
        b = rng.randint(0, 10**18)
        assert gcd(a, b) == math.gcd(a, b), (a, b)


def test_large_values_with_shared_factor_seeded():
    rng = random.Random(777)
    for _ in range(200):
        k = rng.randint(1, 10**9)
        a = rng.randint(1, 10**9)
        b = rng.randint(1, 10**9)
        assert gcd(k * a, k * b) == k * math.gcd(a, b), (k, a, b)


def test_worst_case_fibonacci_recursion_depth_is_ok():
    # Consecutive Fibonacci numbers require the most Euclidean steps.
    fibs = [0, 1]
    while len(fibs) < 80:
        fibs.append(fibs[-1] + fibs[-2])
    a, b = fibs[60], fibs[59]
    assert gcd(a, b) == 1


# ---------- Ordering / argument symmetry around multiples ----------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (21, 35, 7),
        (18, 48, 6),
        (192, 270, 6),
        (462, 1071, 21),
    ],
)
def test_swapped_arguments(a, b, expected):
    assert gcd(a, b) == expected


def test_result_never_exceeds_min_when_both_positive():
    for a in range(1, 80):
        for b in range(1, 80):
            assert gcd(a, b) <= min(a, b)
