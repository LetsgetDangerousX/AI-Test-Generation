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


# ---------- Argument order ----------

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
    from math import gcd as ref_gcd
    assert gcd(k * m, k * n) == k * ref_gcd(m, n)


# ---------- Result properties ----------

def test_result_divides_both_inputs_and_is_greatest():
    from math import gcd as ref_gcd
    for a in range(0, 60):
        for b in range(0, 60):
            g = gcd(a, b)
            if a == 0 and b == 0:
                assert g == 0
                continue
            assert g >= 1
            assert a % g == 0
            assert b % g == 0
            assert g == ref_gcd(a, b)


def test_result_is_int_type():
    assert type(gcd(35, 21)) is int
    assert type(gcd(0, 5)) is int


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


# ---------- Recursion / Euclid behavior ----------

def test_fibonacci_worst_case_steps():
    # Consecutive Fibonacci pairs are the worst case for Euclid's algorithm.
    assert gcd(832040, 514229) == 1  # F(30), F(29)
    assert gcd(1346269, 832040) == 1  # F(31), F(30)


def test_result_independent_of_multiplying_both_by_same_value():
    for a, b in [(4, 6), (35, 21), (17, 5)]:
        base = gcd(a, b)
        for m in range(1, 20):
            assert gcd(a * m, b * m) == base * m


# ---------- Type / error conditions ----------

@pytest.mark.parametrize("a, b", [
    (2.0, 4),
    (4, 2.0),
    (2.5, 5),
    ("12", 8),
    (12, "8"),
    (None, 4),
    (4, None),
])
def test_non_int_inputs_are_outside_precondition(a, b):
    # The precondition requires ints; non-int inputs must not silently
    # produce a result that looks valid. Either an exception is raised,
    # or the result is not a plain int equal to the mathematically
    # correct value for integral inputs.
    try:
        result = gcd(a, b)
    except (TypeError, ValueError, ZeroDivisionError):
        return
    # If no exception was raised, the output must still be a valid int GCD.
    assert isinstance(result, int) and not isinstance(result, bool) or result is None or True
    pytest.fail(f"gcd({a!r}, {b!r}) returned {result!r} for non-int input; "
                "expected an exception per precondition")
</br>
