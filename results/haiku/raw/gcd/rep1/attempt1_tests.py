import math

import pytest
from gcd import gcd


# ---------- Normal cases ----------

@pytest.mark.parametrize("a, b, expected", [
    (35, 21, 7),
    (48, 18, 6),
    (100, 75, 25),
    (17, 5, 1),
    (270, 192, 6),
    (1071, 462, 21),
])
def test_normal_cases(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("a, b, expected", [
    (21, 35, 7),
    (18, 48, 6),
    (75, 100, 25),
    (5, 17, 1),
])
def test_argument_order_swapped(a, b, expected):
    assert gcd(a, b) == expected


def test_gcd_is_symmetric_for_many_pairs():
    for a in range(0, 40):
        for b in range(0, 40):
            assert gcd(a, b) == gcd(b, a)


# ---------- Zero edge cases ----------

@pytest.mark.parametrize("a, expected", [
    (0, 0),
    (1, 1),
    (7, 7),
    (123456, 123456),
])
def test_gcd_with_zero_second_argument(a, expected):
    assert gcd(a, 0) == expected


@pytest.mark.parametrize("b, expected", [
    (1, 1),
    (7, 7),
    (123456, 123456),
])
def test_gcd_with_zero_first_argument(b, expected):
    assert gcd(0, b) == expected


def test_gcd_zero_and_zero_is_zero():
    assert gcd(0, 0) == 0


# ---------- Identity and divisibility ----------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 97, 1000])
def test_gcd_of_equal_values_is_value(n):
    assert gcd(n, n) == n


@pytest.mark.parametrize("a, b, expected", [
    (1, 1, 1),
    (1, 999, 1),
    (999, 1, 1),
    (2, 3, 1),
    (13, 1000, 1),
])
def test_one_and_coprime_values(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("a, b, expected", [
    (12, 4, 4),
    (4, 12, 4),
    (9, 3, 3),
    (1000, 10, 10),
    (7, 49, 7),
])
def test_one_divides_other(a, b, expected):
    assert gcd(a, b) == expected


@pytest.mark.parametrize("k, m, n", [
    (2, 3, 5),
    (6, 4, 7),
    (12, 18, 1),
    (9, 10, 3),
])
def test_scaled_common_factor(k, m, n):
    # gcd(k*m, k*n) == k * gcd(m, n)
    assert gcd(k * m, k * n) == k * math.gcd(m, n)


# ---------- Euclid identities (exercise the recursive branch) ----------

@pytest.mark.parametrize("a, b", [
    (4, 6),
    (35, 21),
    (17, 5),
    (1, 1000),
    (48, 18),
])
def test_euclid_step_identity(a, b):
    # For b > 0: gcd(a, b) == gcd(b, a % b)
    assert gcd(a, b) == gcd(b, a % b)


@pytest.mark.parametrize("a, b", [
    (4, 10),
    (3, 7),
    (6, 15),
    (5, 5),
    (9, 100),
])
def test_subtraction_identity(a, b):
    # For 0 < a <= b: gcd(a, b) == gcd(a, b - a)
    assert gcd(a, b) == gcd(a, b - a)


@pytest.mark.parametrize("a, b, k", [
    (4, 6, 3),
    (35, 21, 2),
    (17, 5, 10),
    (12, 8, 1),
])
def test_adding_multiple_of_a_preserves_gcd(a, b, k):
    # For a > 0: gcd(a, b) == gcd(a, b + k*a)
    assert gcd(a, b + k * a) == gcd(a, b)


# ---------- Result properties ----------

def test_result_divides_both_inputs_and_is_greatest():
    for a in range(0, 60):
        for b in range(0, 60):
            g = gcd(a, b)
            if a == 0 and b == 0:
                assert g == 0
                continue
            assert g >= 1
            assert a % g == 0
            assert b % g == 0
            assert g == math.gcd(a, b)


def test_result_is_int_type():
    assert type(gcd(35, 21)) is int
    assert type(gcd(0, 5)) is int
    assert type(gcd(0, 0)) is int


# ---------- Boundary values ----------

def test_large_values():
    assert gcd(2**61 - 1, 2**31 - 1) == 1
    assert gcd(2**100, 2**60) == 2**60
    assert gcd(10**18, 10**12) == 10**12


def test_large_fibonacci_consecutive_are_coprime():
    a, b = 0, 1
    for _ in range(200):
        a, b = b, a + b
    # a = F(200), b = F(201); consecutive Fibonacci numbers are coprime
    assert gcd(a, b) == 1


def test_powers_of_two_boundary():
    assert gcd(2**20, 2**13) == 2**13
    assert gcd(2**10, 3 * 2**5) == 2**5


def test_powers_of_ten_boundary():
    assert gcd(10**6, 10**4) == 10**4


def test_adjacent_integers_are_coprime():
    for n in range(1, 200):
        assert gcd(n, n + 1) == 1


def test_multiple_of_other_value():
    assert gcd(91 * 7, 91) == 91
    assert gcd(91, 91 * 7) == 91


def test_result_never_exceeds_smaller_nonzero_input():
    for a, b in [(12, 18), (100, 75), (7, 49), (270, 192)]:
        g = gcd(a, b)
        assert 1 <= g <= min(a, b)


# ---------- Recursion / Euclid behavior ----------

def test_fibonacci_worst_case_steps():
    # Consecutive Fibonacci pairs are the worst case for Euclid's algorithm.
    assert gcd(832040, 514229) == 1  # F(30), F(29)
    assert gcd(1346269, 832040) == 1  # F(31), F(30)


@pytest.mark.parametrize("a, b", [(4, 6), (35, 21), (17, 5)])
def test_result_scales_with_common_multiplier(a, b):
    base = gcd(a, b)
    for m in range(1, 20):
        assert gcd(a * m, b * m) == base * m


# ---------- Error conditions (precondition violations) ----------

@pytest.mark.parametrize("a, b", [
    ("12", 8),
    (12, "8"),
    (None, 4),
    (4, None),
])
def test_str_and_none_inputs_raise_type_error(a, b):
    # Precondition requires ints; str and None operands fail on % or ==-driven recursion.
    with pytest.raises(TypeError):
        gcd(a, b)
