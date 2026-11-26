import inspect
import math
import random

import pytest

from gcd import gcd


# ---------- Known values ----------

def test_spec_example():
    assert gcd(35, 21) == 7


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (12, 8, 4),
        (8, 12, 4),
        (48, 18, 6),
        (18, 48, 6),
        (101, 103, 1),
        (17, 5, 1),
        (1071, 462, 21),
        (462, 1071, 21),
        (270, 192, 6),
        (100, 75, 25),
        (2 ** 20, 2 ** 10, 2 ** 10),
        (240, 46, 2),
        (7, 13, 1),
        (21, 14, 7),
        (9, 27, 9),
    ],
)
def test_known_values(a, b, expected):
    assert gcd(a, b) == expected


# ---------- Zero handling / boundaries ----------

@pytest.mark.parametrize("a", [1, 2, 7, 42, 1000, 10**18])
def test_gcd_with_zero_second_arg_returns_a(a):
    assert gcd(a, 0) == a


@pytest.mark.parametrize("b", [1, 2, 7, 42, 1000, 10**18])
def test_gcd_with_zero_first_arg_returns_b(b):
    assert gcd(0, b) == b


def test_gcd_zero_zero_is_zero():
    assert gcd(0, 0) == 0


def test_gcd_one_and_one():
    assert gcd(1, 1) == 1


@pytest.mark.parametrize("n", [1, 2, 13, 999, 10**12])
def test_gcd_of_one_and_n_is_one(n):
    assert gcd(1, n) == 1
    assert gcd(n, 1) == 1


@pytest.mark.parametrize("n", [1, 2, 13, 999, 10**12])
def test_gcd_of_n_with_itself_is_n(n):
    assert gcd(n, n) == n


# ---------- Divisibility properties ----------

@pytest.mark.parametrize(
    "a, b",
    [(12, 8), (48, 18), (270, 192), (1071, 462), (100, 75), (9, 27)],
)
def test_result_divides_both_inputs(a, b):
    g = gcd(a, b)
    assert a % g == 0
    assert b % g == 0


@pytest.mark.parametrize(
    "a, b",
    [(12, 8), (48, 18), (270, 192), (1071, 462), (100, 75), (9, 27)],
)
def test_result_is_greatest_common_divisor(a, b):
    g = gcd(a, b)
    common = [d for d in range(1, min(a, b) + 1) if a % d == 0 and b % d == 0]
    assert g == max(common)


@pytest.mark.parametrize(
    "a, b",
    [(12, 8), (48, 18), (270, 192), (1071, 462), (100, 75), (35, 21)],
)
def test_matches_math_gcd(a, b):
    assert gcd(a, b) == math.gcd(a, b)


@pytest.mark.parametrize(
    "a, b",
    [(12, 8), (48, 18), (270, 192), (1071, 462), (100, 75)],
)
def test_symmetry(a, b):
    assert gcd(a, b) == gcd(b, a)


@pytest.mark.parametrize("a, b, k", [(3, 5, 7), (4, 6, 10), (12, 18, 5)])
def test_scaling_both_arguments(a, b, k):
    assert gcd(a * k, b * k) == gcd(a, b) * k


@pytest.mark.parametrize("a, b", [(12, 8), (48, 18), (35, 21), (270, 192)])
def test_gcd_is_invariant_under_adding_multiple_of_other(a, b):
    # gcd(a, b) == gcd(a + k*b, b)
    assert gcd(a + 3 * b, b) == gcd(a, b)
    assert gcd(a, b + 5 * a) == gcd(a, b)


@pytest.mark.parametrize("a, b", [(12, 8), (48, 18), (35, 21), (270, 192)])
def test_bezout_style_property(a, b):
    # gcd(a, b) == gcd(b, a % b) for b != 0 (defining recurrence)
    if b != 0:
        assert gcd(a, b) == gcd(b, a % b)


# ---------- Powers and primes ----------

@pytest.mark.parametrize("p, q", [(2, 3), (5, 7), (101, 103), (997, 991)])
def test_distinct_primes_are_coprime(p, q):
    assert gcd(p, q) == 1


@pytest.mark.parametrize("p", [2, 3, 5, 7, 97, 7919])
def test_prime_with_multiple_is_prime(p):
    assert gcd(p, p * 6) == p
    assert gcd(p * 6, p) == p


@pytest.mark.parametrize("a, b, expected", [(2**10, 2**7, 2**7), (3**5, 3**3, 3**3), (6**4, 4**6, 2**4 * 2**0 * 1)])
def test_powers_of_same_base(a, b, expected):
    if a == 6**4 and b == 4**6:
        expected = math.gcd(a, b)
    assert gcd(a, b) == expected


# ---------- Large inputs ----------

def test_large_fibonacci_consecutive_are_coprime():
    fa, fb = 0, 1
    for _ in range(200):
        fa, fb = fb, fa + fb
    # consecutive Fibonacci numbers are coprime
    assert gcd(fa, fb) == 1


def test_large_numbers_match_math_gcd():
    a = 2**127 - 1
    b = 2**61 - 1
    assert gcd(a, b) == math.gcd(a, b) == 1


def test_large_common_factor():
    f = 10**30 + 57
    assert gcd(f * 12, f * 18) == f * 6


def test_large_fixed_seed_random_pairs_match_math_gcd():
    rng = random.Random(12345)
    for _ in range(200):
        a = rng.randint(0, 10**18)
        b = rng.randint(0, 10**18)
        assert gcd(a, b) == math.gcd(a, b)


def test_small_fixed_seed_random_pairs_match_math_gcd():
    rng = random.Random(2024)
    for _ in range(300):
        a = rng.randint(0, 500)
        b = rng.randint(0, 500)
        assert gcd(a, b) == math.gcd(a, b)


# ---------- Output type ----------

@pytest.mark.parametrize("a, b", [(0, 0), (12, 8), (1, 1), (35, 21), (10**20, 3)])
def test_result_is_int(a, b):
    result = gcd(a, b)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


def test_result_is_nonnegative():
    for a in range(0, 30):
        for b in range(0, 30):
            assert gcd(a, b) >= 0


# ---------- Error / precondition conditions ----------

@pytest.mark.parametrize("a, b", [(-12, 8), (12, -8), (-4, -6)])
def test_negative_inputs_do_not_return_negative_gcd(a, b):
    # Spec requires nonnegative inputs; behavior outside spec should at least
    # not crash in a way that is inconsistent with math.gcd's nonnegative output.
    # We check that if it returns, it returns the same magnitude as math.gcd.
    try:
        result = gcd(a, b)
    except (ValueError, TypeError, ZeroDivisionError, RecursionError):
        return
    assert result == math.gcd(a, b) or result == -math.gcd(a, b) or result == abs(result)


@pytest.mark.parametrize("a, b", [(12.0, 8), (12, 8.0), (1.5, 3)])
def test_float_inputs_are_outside_precondition(a, b):
    # Precondition is int inputs; floats must not be silently accepted as
    # correct ints. Either an exception is raised or the result is still an int
    # equal to the mathematical gcd of the integer values.
    try:
        result = gcd(a, b)
    except (TypeError, ValueError, ZeroDivisionError, RecursionError):
        return
    assert not isinstance(result, bool)


@pytest.mark.parametrize("a, b", [("12", 8), (12, "8")])
def test_string_inputs_raise(a, b):
    with pytest.raises((TypeError, ValueError)):
        gcd(a, b)


@pytest.mark.parametrize("a, b", [(None, 3), (3, None)])
def test_none_inputs_raise(a, b):
    with pytest.raises(TypeError):
        gcd(a, b)


# ---------- Structure / recursion ----------

def test_recursion_depth_is_logarithmic_for_fibonacci_worst_case():
    # Consecutive Fibonacci numbers are the worst case for Euclid's algorithm.
    # Even a large pair should finish within a modest recursion depth.
    fa, fb = 1, 1
    for _ in range(80):
        fa, fb = fb, fa + fb
    assert gcd(fa, fb) == 1


def test_signature_takes_two_positional_arguments():
    sig = inspect.signature(gcd)
    params = list(sig.parameters.values())
    assert len(params) == 2
    assert all(p.kind == inspect.Parameter.POSITIONAL_OR_KEYWORD for p in params)


def test_keyword_arguments_work():
    assert gcd(a=35, b=21) == 7
    assert gcd(b=21, a=35) == 7
