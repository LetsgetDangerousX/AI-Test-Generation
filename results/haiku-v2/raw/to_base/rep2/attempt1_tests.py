import string

import pytest

from to_base import to_base

DIGITS = string.digits + string.ascii_uppercase


# ---------------------------------------------------------------------------
# Known values, including the specification example
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "num,b,expected",
    [
        # Base 2
        (1, 2, "1"),
        (2, 2, "10"),
        (3, 2, "11"),
        (5, 2, "101"),
        (7, 2, "111"),
        (10, 2, "1010"),
        (35, 2, "100011"),
        (255, 2, "11111111"),
        (1000, 2, "1111101000"),
        (2**64 - 1, 2, "1" * 64),
        # Base 3
        (5, 3, "12"),
        (9, 3, "100"),
        (26, 3, "222"),
        (27, 3, "1000"),
        # Base 4
        (6, 4, "12"),
        (16, 4, "100"),
        # Base 5
        (125, 5, "1000"),
        (24, 5, "44"),
        # Base 7
        (48, 7, "66"),
        (49, 7, "100"),
        # Base 8
        (8, 8, "10"),
        (64, 8, "100"),
        (255, 8, "377"),
        # Base 10
        (1, 10, "1"),
        (10, 10, "10"),
        (100, 10, "100"),
        (12345, 10, "12345"),
        (10**18, 10, "1" + "0" * 18),
        (2**64 - 1, 10, "18446744073709551615"),
        # Base 12 (uses letters for digits 10 and 11)
        (10, 12, "A"),
        (11, 12, "B"),
        (12, 12, "10"),
        (143, 12, "BB"),
        # Base 16 (includes the specification example)
        (10, 16, "A"),
        (15, 16, "F"),
        (16, 16, "10"),
        (31, 16, "1F"),
        (255, 16, "FF"),
        (256, 16, "100"),
        (1000, 16, "3E8"),
        (2**31 - 1, 16, "7FFFFFFF"),
        (2**32, 16, "100000000"),
        (2**64 - 1, 16, "F" * 16),
        # Base 36 (digit 35 maps to 'Z', digit 10 maps to 'A')
        (1, 36, "1"),
        (10, 36, "A"),
        (31, 36, "V"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (255, 36, "73"),
        (1000, 36, "RS"),
        (36**2 - 1, 36, "ZZ"),
    ],
)
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


def test_example_from_specification():
    assert to_base(31, 16) == "1F"


# ---------------------------------------------------------------------------
# Single-digit and boundary behaviour for every supported base
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_one_is_always_digit_one(b):
    assert to_base(1, b) == "1"


@pytest.mark.parametrize("b", range(2, 37))
def test_largest_single_digit_is_last_symbol(b):
    # The highest digit of base b is DIGITS[b-1]; it must not overflow or shift.
    assert to_base(b - 1, b) == DIGITS[b - 1]


@pytest.mark.parametrize("b", range(2, 37))
def test_base_itself_is_one_zero(b):
    assert to_base(b, b) == "10"


@pytest.mark.parametrize("b", range(2, 37))
def test_b_squared_is_one_zero_zero(b):
    assert to_base(b * b, b) == "100"
    assert to_base(b * b - 1, b) == DIGITS[b - 1] * 2


@pytest.mark.parametrize("b", range(2, 37))
def test_all_max_digit_numbers(b):
    # b**k - 1 is k copies of the top digit; catches off-by-one errors.
    for k in range(1, 6):
        assert to_base(b**k - 1, b) == DIGITS[b - 1] * k


@pytest.mark.parametrize("b", range(2, 37))
def test_power_of_base_is_one_followed_by_zeros(b):
    for k in range(1, 6):
        assert to_base(b**k, b) == "1" + "0" * k


@pytest.mark.parametrize("b", range(2, 37))
def test_each_single_digit_maps_to_its_symbol(b):
    # Every digit value d < b must map to DIGITS[d] exactly.
    for d in range(1, b):
        assert to_base(d, b) == DIGITS[d]


@pytest.mark.parametrize("b", range(2, 37))
def test_two_digit_values_are_ordered_correctly(b):
    # digit pair (hi, lo) encodes hi*b + lo; checks digit order is not reversed.
    hi, lo = 1, 0
    assert to_base(hi * b + lo, b) == DIGITS[hi] + DIGITS[lo]
    hi, lo = b - 1, 1
    assert to_base(hi * b + lo, b) == DIGITS[hi] + DIGITS[lo]


# ---------------------------------------------------------------------------
# Structural properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_round_trip_with_builtin_int(b):
    values = list(range(1, 300)) + [2**31 - 1, 2**32, 2**64 - 1, 10**18]
    for num in values:
        assert int(to_base(num, b), b) == num


@pytest.mark.parametrize("b", range(2, 37))
def test_no_leading_zeros(b):
    for num in range(1, 300):
        result = to_base(num, b)
        assert result[0] != "0", f"leading zero for num={num}, b={b}: {result!r}"


@pytest.mark.parametrize("b", range(2, 37))
def test_only_valid_digits_for_base(b):
    allowed = set(DIGITS[:b])
    for num in range(1, 300):
        result = to_base(num, b)
        assert set(result) <= allowed, f"invalid digit for num={num}, b={b}: {result!r}"


@pytest.mark.parametrize("b", range(2, 37))
def test_length_matches_digit_count(b):
    # Result length must equal the number of base-b digits, i.e. floor(log_b(num)) + 1.
    for num in range(1, 300):
        expected_len = 1
        n = num
        while n >= b:
            n //= b
            expected_len += 1
        assert len(to_base(num, b)) == expected_len


def test_output_is_uppercase_only():
    for b in range(11, 37):
        for num in range(1, 200):
            result = to_base(num, b)
            assert result == result.upper()
            assert result.lower() != result or not any(c.isalpha() for c in result)


def test_returns_str_type():
    assert isinstance(to_base(1, 2), str)
    assert isinstance(to_base(31, 16), str)
    assert isinstance(to_base(2**64 - 1, 36), str)


def test_result_is_non_empty_for_positive_input():
    for b in range(2, 37):
        for num in range(1, 50):
            assert to_base(num, b) != ""


def test_consecutive_values_increase_in_base_36():
    for num in range(1, 500):
        assert int(to_base(num, 36), 36) + 1 == int(to_base(num + 1, 36), 36)


def test_repeated_calls_are_independent():
    # No state should leak between calls.
    first = to_base(1000, 16)
    to_base(5, 2)
    to_base(99999, 36)
    assert to_base(1000, 16) == first == "3E8"


# ---------------------------------------------------------------------------
# Comparison with the standard library
# ---------------------------------------------------------------------------

def test_matches_stdlib_binary_octal_hex_for_small_range():
    # Single test with a bounded loop, so runtime stays small.
    for num in range(1, 1000):
        assert to_base(num, 2) == format(num, "b"), num
        assert to_base(num, 8) == format(num, "o"), num
        assert to_base(num, 16) == format(num, "X"), num


def test_large_values_round_trip_in_base_36():
    for num in [10**30, 10**30 + 7, 2**100, 2**100 - 1, 36**20 - 1, 36**20]:
        assert int(to_base(num, 36), 36) == num


# ---------------------------------------------------------------------------
# Error conditions (outside the specified precondition)
# ---------------------------------------------------------------------------

def test_base_37_is_rejected_for_digit_36():
    # For b=37 and num=36, the digit 36 has no symbol, so the implementation
    # must fail loudly rather than return a wrong string.
    with pytest.raises((IndexError, ValueError)):
        to_base(36, 37)


def test_base_zero_is_rejected():
    with pytest.raises(ZeroDivisionError):
        to_base(5, 0)
