import math

import pytest

from gcd import gcd


# --- Spec example and basic cases ---

def test_spec_example_35_21():
    assert gcd(35, 21) == 7


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (12, 8, 4),
        (8, 12, 4),
        (54, 24, 6),
        (48, 18, 6),
        (100, 75, 25),
        (17, 5, 1),
        (1071, 462, 21),
        (270, 192, 6),
    ],
)
def test_normal_cases(a, b, expected):
    assert gcd(a, b) == expected


# --- Boundary and edge cases ---

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (1, 1, 1),
        (1, 999999, 1),
        (999999, 1, 1),
        (7, 7, 7),
        (42, 42, 42),
        (0, 5, 5),
        (5, 0, 5),
        (0, 1, 1),
        (1, 0, 1),
        (0, 1000000, 1000000),
        (1000000, 0, 1000000),
    ],
)
def test_edge_and_boundary_cases(a, b, expected):
    assert gcd(a, b) == expected


def test_gcd_of_zero_and_zero_is_zero():
    assert gcd(0, 0) == 0


@pytest.mark.parametrize("n", [1, 2, 3, 10, 97, 12345])
def test_gcd_with_self_is_self(n):
    assert gcd(n, n) == n


@pytest.mark.parametrize("n", [1, 2, 3, 10, 97, 12345])
def test_gcd_with_zero_is_self_both_orders(n):
    assert gcd(n, 0) == n
    assert gcd(0, n) == n


@pytest.mark.parametrize(
    "a, b",
    [
        (2, 3),
        (5, 7),
        (14, 15),
        (99, 100),
        (1024, 2187),
        (121, 1000),
    ],
)
def test_coprime_pairs_return_one(a, b):
    assert gcd(a, b) == 1


@pytest.mark.parametrize(
    "k, m, n",
    [
        (3, 4, 5),
        (6, 7, 11),
        (12, 2, 9),
        (1000, 3, 7),
    ],
)
def test_common_factor_scaling(k, m, n):
    # gcd(k*m, k*n) == k * gcd(m, n) when gcd(m, n) == 1
    assert gcd(k * m, k * n) == k


@pytest.mark.parametrize("a, b", [(2**20, 2**12), (2**31 - 1, 2**31 - 1), (10**18, 10**9)])
def test_large_values(a, b):
    assert gcd(a, b) == math.gcd(a, b)


def test_consecutive_fibonacci_numbers_are_coprime():
    # Fibonacci numbers are a classic worst case for Euclid's algorithm (deep recursion).
    fib = [0, 1]
    while len(fib) < 60:
        fib.append(fib[-1] + fib[-2])
    for i in range(1, 58):
        assert gcd(fib[i + 1], fib[i]) == 1


def test_fibonacci_deep_recursion_large_input():
    # F(90) and F(60) share gcd F(gcd(90, 60)) = F(30)
    def fib(n):
        x, y = 0, 1
        for _ in range(n):
            x, y = y, x + y
        return x

    assert gcd(fib(90), fib(60)) == fib(30)


# --- Mathematical properties ---

@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (0, 9), (13, 0), (100, 75)])
def test_commutativity(a, b):
    assert gcd(a, b) == gcd(b, a)


@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (1071, 462), (0, 9), (9, 0)])
def test_result_divides_both_operands(a, b):
    g = gcd(a, b)
    assert g > 0
    assert a % g == 0
    assert b % g == 0


@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (1071, 462), (100, 75)])
def test_result_is_greatest_common_divisor(a, b):
    g = gcd(a, b)
    # No larger common divisor exists.
    for d in range(g + 1, max(a, b) + 1):
        assert not (a % d == 0 and b % d == 0), f"{d} is a larger common divisor"


@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (1071, 462)])
def test_gcd_is_multiple_of_any_common_divisor(a, b):
    g = gcd(a, b)
    for d in range(1, min(a, b) + 1):
        if a % d == 0 and b % d == 0:
            assert g % d == 0


@pytest.mark.parametrize("a, b", [(35, 21), (48, 18), (12, 8)])
def test_lcm_identity(a, b):
    # gcd(a, b) * lcm(a, b) == a * b
    lcm = a * b // gcd(a, b)
    assert gcd(a, b) * lcm == a * b
    assert lcm % a == 0 and lcm % b == 0


@pytest.mark.parametrize("a, b, c", [(12, 18, 24), (35, 21, 14), (100, 75, 50)])
def test_associativity_over_three_values(a, b, c):
    assert gcd(gcd(a, b), c) == gcd(a, gcd(b, c))


# --- Exhaustive deterministic check against a reference ---

def test_exhaustive_small_range_matches_reference():
    for a in range(0, 60):
        for b in range(0, 60):
            assert gcd(a, b) == math.gcd(a, b), f"mismatch at gcd({a}, {b})"


def test_exhaustive_small_range_matches_brute_force():
    def brute(a, b):
        if a == 0 and b == 0:
            return 0
        best = 0
        for d in range(1, max(a, b) + 1):
            if a % d == 0 and b % d == 0:
                best = d
        return best

    for a in range(0, 25):
        for b in range(0, 25):
            assert gcd(a, b) == brute(a, b), f"mismatch at gcd({a}, {b})"


# --- Return type ---

@pytest.mark.parametrize("a, b", [(35, 21), (0, 5), (5, 0), (0, 0)])
def test_return_type_is_int(a, b):
    assert type(gcd(a, b)) is int
