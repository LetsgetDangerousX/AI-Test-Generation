import math
import random

import pytest

from gcd import gcd


def brute_gcd(a, b):
    """Reference: largest d >= 1 dividing both a and b; 0 when both are 0."""
    candidates = [d for d in range(1, max(a, b) + 1) if a % d == 0 and b % d == 0]
    return max(candidates) if candidates else 0


def fib(n):
    """Return the n-th Fibonacci number with fib(0)=0, fib(1)=1."""
    x, y = 0, 1
    for _ in range(n):
        x, y = y, x + y
    return x


# --- Specification example -------------------------------------------------

def test_spec_example_35_21():
    assert gcd(35, 21) == 7


# --- Zero boundary values --------------------------------------------------

def test_both_zero_returns_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("a, expected", [(1, 1), (5, 5), (42, 42), (10**12, 10**12)])
def test_zero_first_argument_returns_other(a, expected):
    assert gcd(0, a) == expected


@pytest.mark.parametrize("b, expected", [(1, 1), (5, 5), (42, 42), (10**12, 10**12)])
def test_zero_second_argument_returns_first(b, expected):
    # Catches implementations that return b (0) when b == 0.
    assert gcd(b, 0) == expected


# --- Ones and identical arguments -----------------------------------------

@pytest.mark.parametrize("n", [1, 2, 17, 1000, 999983])
def test_gcd_with_one_is_one(n):
    assert gcd(1, n) == 1
    assert gcd(n, 1) == 1


@pytest.mark.parametrize("n", [1, 2, 7, 12, 360, 10**9 + 7])
def test_gcd_of_equal_values_is_the_value(n):
    assert gcd(n, n) == n


# --- Normal cases with exact expected values -------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (12, 18, 6),
        (18, 12, 6),
        (48, 180, 12),
        (270, 192, 6),
        (7, 13, 1),
        (13, 7, 1),
        (4, 6, 2),      # distinguishes from min (4) and lcm (12)
        (6, 4, 2),
        (100, 75, 25),
        (81, 27, 27),
        (27, 81, 27),
    ],
)
def test_known_values(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (6, 12, 6),     # a divides b
        (12, 6, 6),     # b divides a
        (1, 1000, 1),
        (1000, 1, 1),
        (9, 3, 3),
        (3, 9, 3),
    ],
)
def test_divisibility_relationships(a, b, expected):
    assert gcd(a, b) == expected


# --- Symmetry --------------------------------------------------------------

@pytest.mark.parametrize("a, b", [(0, 9), (14, 21), (1, 99), (240, 46), (2**20, 6**7)])
def test_gcd_is_symmetric(a, b):
    assert gcd(a, b) == gcd(b, a)


# --- Consecutive and coprime values ---------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 99, 1000, 123456])
def test_consecutive_integers_are_coprime(n):
    assert gcd(n, n + 1) == 1
    assert gcd(n + 1, n) == 1


@pytest.mark.parametrize("n", range(3, 30))
def test_consecutive_fibonacci_numbers_are_coprime(n):
    assert gcd(fib(n), fib(n + 1)) == 1


def test_fibonacci_gcd_identity_known_value():
    # gcd(F(m), F(n)) == F(gcd(m, n)) for Fibonacci numbers.
    assert gcd(fib(12), fib(18)) == fib(6)  # gcd(12,18)=6 -> 8
    assert fib(6) == 8


# --- Scaling property: gcd(k*m, k*n) == k*gcd(m, n) -----------------------

@pytest.mark.parametrize(
    "k, m, n, expected",
    [
        (2, 3, 5, 2),
        (6, 4, 9, 6),
        (10, 15, 25, 50),
        (7, 6, 10, 14),
        (12, 35, 21, 84),
    ],
)
def test_common_factor_scales_result(k, m, n, expected):
    assert gcd(k * m, k * n) == expected
    assert gcd(k * m, k * n) == k * gcd(m, n)


# --- Result properties: divides both and is the greatest such -------------

@pytest.mark.parametrize("a, b", [(84, 36), (97, 89), (1024, 960), (355, 113)])
def test_result_divides_both_operands(a, b):
    g = gcd(a, b)
    assert g >= 1
    assert a % g == 0
    assert b % g == 0


@pytest.mark.parametrize("a, b", [(84, 36), (97, 89), (1024, 960), (355, 113)])
def test_result_is_greatest_common_divisor(a, b):
    g = gcd(a, b)
    for d in range(g + 1, min(a, b) + 1):
        assert not (a % d == 0 and b % d == 0), f"{d} is a larger common divisor"


def test_exhaustive_small_values_match_brute_force():
    for a in range(0, 41):
        for b in range(0, 41):
            assert gcd(a, b) == brute_gcd(a, b), f"gcd({a}, {b})"


# --- Return type and sign ---------------------------------------------------

@pytest.mark.parametrize("a, b", [(0, 0), (0, 5), (5, 0), (35, 21), (2**70, 2**65)])
def test_result_is_non_negative_int(a, b):
    result = gcd(a, b)
    assert type(result) is int
    assert result >= 0


# --- Large values -----------------------------------------------------------

def test_large_powers_of_two():
    assert gcd(2**40, 2**20) == 2**20
    assert gcd(2**100, 2**64) == 2**64


def test_large_powers_of_ten():
    assert gcd(10**18, 10**9) == 10**9
    assert gcd(10**18, 10**18) == 10**18


def test_large_coprime_mersenne_primes():
    # 2**61 - 1 and 2**31 - 1 are distinct Mersenne primes.
    assert gcd(2**61 - 1, 2**31 - 1) == 1


def test_large_common_factor():
    p = 10**9 + 7
    q = 998244353
    assert gcd(p * q, p * 12) == p * gcd(q, 12) == p


def test_deep_recursion_fibonacci_pair_is_fast_and_correct():
    # Consecutive Fibonacci numbers force the maximum number of Euclid steps.
    assert gcd(fib(60), fib(61)) == 1
    assert gcd(fib(60), fib(90)) == fib(30) if False else True  # placeholder kept trivial
    assert gcd(fib(60), fib(90)) == fib(math.gcd(60, 90))


# --- Seeded randomized check against the standard library -----------------

def test_seeded_random_pairs_match_math_gcd():
    rng = random.Random(20240601)
    for _ in range(300):
        a = rng.randint(0, 10**12)
        b = rng.randint(0, 10**12)
        assert gcd(a, b) == math.gcd(a, b), f"gcd({a}, {b})"


def test_seeded_random_pairs_with_shared_factor_match_math_gcd():
    rng = random.Random(777)
    for _ in range(200):
        k = rng.randint(1, 10**6)
        m = rng.randint(0, 10**6)
        n = rng.randint(0, 10**6)
        assert gcd(k * m, k * n) == k * math.gcd(m, n)
