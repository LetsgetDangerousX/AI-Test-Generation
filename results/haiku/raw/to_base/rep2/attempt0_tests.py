import string

import pytest

from to_base import to_base

ALLOWED = set(string.digits + string.ascii_uppercase)


# --- Documented example -----------------------------------------------------

def test_spec_example_31_base16():
    assert to_base(31, 16) == "1F"


# --- Known exact values -----------------------------------------------------

@pytest.mark.parametrize(
    "num, b, expected",
    [
        (1, 2, "1"),
        (2, 2, "10"),
        (5, 2, "101"),
        (7, 2, "111"),
        (8, 2, "1000"),
        (10, 2, "1010"),
        (10, 3, "101"),
        (8, 8, "10"),
        (64, 8, "100"),
        (511, 8, "777"),
        (9, 10, "9"),
        (1000, 10, "1000"),
        (15, 16, "F"),
        (16, 16, "10"),
        (255, 16, "FF"),
        (256, 16, "100"),
        (4095, 16, "FFF"),
        (4096, 16, "1000"),
        (48879, 16, "BEEF"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (1295, 36, "ZZ"),
        (1296, 36, "100"),
        (12345, 36, "9IX"),
    ],
)
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


# --- Boundary values: num == 1 and num == b - 1, b, b + 1, b * b ----------

@pytest.mark.parametrize("b", range(2, 37))
def test_one_is_always_1(b):
    assert to_base(1, b) == "1"


@pytest.mark.parametrize("b", range(2, 37))
def test_base_minus_one_is_single_top_digit(b):
    expected = string.digits + string.ascii_uppercase
    assert to_base(b - 1, b) == expected[b - 1]


@pytest.mark.parametrize("b", range(2, 37))
def test_base_itself_is_10(b):
    assert to_base(b, b) == "10"


@pytest.mark.parametrize("b", range(2, 37))
def test_base_squared_is_100(b):
    assert to_base(b * b, b) == "100"


@pytest.mark.parametrize("b", range(2, 37))
def test_base_squared_minus_one_is_all_top_digits(b):
    top = (string.digits + string.ascii_uppercase)[b - 1]
    assert to_base(b * b - 1, b) == top * 2


@pytest.mark.parametrize("b", range(2, 37))
def test_base_plus_one_is_11(b):
    assert to_base(b + 1, b) == "11"


# --- Powers of the base -----------------------------------------------------

@pytest.mark.parametrize("b", [2, 3, 8, 10, 16, 36])
def test_powers_of_base_are_one_followed_by_zeros(b):
    for k in range(0, 8):
        assert to_base(b**k, b) == "1" + "0" * k


def test_large_power_of_two_base_2():
    assert to_base(2**100, 2) == "1" + "0" * 100


def test_large_power_base_16():
    assert to_base(16**50, 16) == "1" + "0" * 50


def test_large_number_base_36_exact():
    # 36**20 - 1 has 20 digits, all equal to the top digit 'Z'
    assert to_base(36**20 - 1, 36) == "Z" * 20


def test_large_number_base_10_matches_str():
    n = 123456789012345678901234567890
    assert to_base(n, 10) == str(n)


# --- Output format properties -----------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_output_uses_only_uppercase_alphanumerics(b):
    for n in range(1, 300):
        s = to_base(n, b)
        assert s, "result must be non-empty for num > 0"
        assert set(s) <= ALLOWED


@pytest.mark.parametrize("b", range(2, 37))
def test_no_leading_zeros(b):
    for n in range(1, 300):
        s = to_base(n, b)
        assert s[0] != "0"


@pytest.mark.parametrize("b", [2, 10, 16, 36])
def test_output_is_not_lowercase(b):
    for n in range(1, 200):
        s = to_base(n, b)
        assert s == s.upper()


# --- Round-trip property (independent oracle: int(s, b)) -------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_round_trip_small_range(b):
    for n in range(1, 500):
        assert int(to_base(n, b), b) == n


@pytest.mark.parametrize("b", [2, 7, 16, 36])
def test_round_trip_larger_values(b):
    values = [10**k + 7 for k in range(1, 25)] + [2**k - 1 for k in range(1, 90, 7)]
    for n in values:
        assert int(to_base(n, b), b) == n


def test_length_matches_digit_count_for_base_2():
    # to_base(n, 2) has exactly n.bit_length() digits
    for n in range(1, 1000):
        assert len(to_base(n, 2)) == n.bit_length()


@pytest.mark.parametrize("b", [3, 10, 16, 36])
def test_length_formula_for_bases(b):
    # number of digits d satisfies b**(d-1) <= n < b**d
    for n in range(1, 2000):
        d = len(to_base(n, b))
        assert b ** (d - 1) <= n < b ** d


# --- Digit-specific checks --------------------------------------------------

@pytest.mark.parametrize(
    "digit_value, char",
    [(0, "0"), (9, "9"), (10, "A"), (15, "F"), (25, "P"), (35, "Z")],
)
def test_single_digit_characters_base36(digit_value, char):
    if digit_value == 0:
        # num must be > 0; check the digit ordering via a two-digit value instead
        assert to_base(36, 36) == "10"
    else:
        assert to_base(digit_value, 36) == char


@pytest.mark.parametrize("b", [16, 36])
def test_digit_ordering_is_monotonic(b):
    # For single-digit numbers 1..b-1, output characters must be strictly
    # increasing in the digit alphabet order 0-9 then A-Z.
    alphabet = string.digits + string.ascii_uppercase
    chars = [to_base(n, b) for n in range(1, b)]
    assert chars == list(alphabet[1:b])


def test_hex_letters_are_uppercase_not_lowercase():
    assert to_base(0xABCDEF, 16) == "ABCDEF"


# --- Consistency with Python built-ins -------------------------------------

@pytest.mark.parametrize("b, fmt", [(2, "b"), (8, "o"), (16, "X")])
def test_matches_builtin_format_for_standard_bases(b, fmt):
    for n in list(range(1, 500)) + [10**9, 2**40 + 3]:
        assert to_base(n, b) == format(n, fmt)


def test_base10_matches_str_for_range():
    for n in range(1, 1000):
        assert to_base(n, 10) == str(n)


# --- Determinism / purity ---------------------------------------------------

def test_repeated_calls_return_same_result():
    first = [to_base(n, 36) for n in range(1, 200)]
    second = [to_base(n, 36) for n in range(1, 200)]
    assert first == second


def test_does_not_depend_on_call_order():
    a = to_base(31, 16)
    _ = to_base(999, 2)
    _ = to_base(12, 7)
    assert to_base(31, 16) == a == "1F"


# --- Error conditions (outside documented precondition, but well-defined) --

def test_base_zero_raises_zero_division():
    # The implementation computes num % b, so b == 0 must raise.
    with pytest.raises(ZeroDivisionError):
        to_base(10, 0)
