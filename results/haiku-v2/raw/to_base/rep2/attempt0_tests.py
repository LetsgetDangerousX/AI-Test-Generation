import string

import pytest

from to_base import to_base

DIGITS = string.digits + string.ascii_uppercase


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
        (9, 3, "100"),
        (26, 3, "222"),
        (27, 3, "1000"),
        # Base 4
        (6, 4, "12"),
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
        # Base 16 (includes the spec example)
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
        # Base 36 (digit 35 must map to 'Z', digit 10 to 'A')
        (1, 36, "1"),
        (31, 36, "V"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (255, 36, "73"),
        (1000, 36, "RS"),
    ],
)
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


@pytest.mark.parametrize("b", range(2, 37))
def test_single_digit_values(b):
    assert to_base(1, b) == "1"
    assert to_base(b - 1, b) == DIGITS[b - 1]
    assert to_base(b, b) == "10"


@pytest.mark.parametrize("b", range(2, 37))
def test_largest_single_digit_is_last_symbol(b):
    # Boundary: the highest digit of base b is DIGITS[b-1]; b-1 must not overflow.
    assert to_base(b - 1, b) == DIGITS[b - 1]
    assert to_base(b * 0 + b - 1, b) == DIGITS[b - 1]


@pytest.mark.parametrize("b", range(2, 37))
def test_all_max_digits_numbers(b):
    # b**k - 1 is k copies of the top digit; catches off-by-one errors.
    for k in range(1, 6):
        assert to_base(b**k - 1, b) == DIGITS[b - 1] * k


@pytest.mark.parametrize("b", range(2, 37))
def test_power_of_base_is_one_followed_by_zeros(b):
    for k in range(1, 6):
        assert to_base(b**k, b) == "1" + "0" * k


@pytest.mark.parametrize("b", range(2, 37))
def test_round_trip_with_builtin_int(b):
    values = list(range(1, 300)) + [2**31 - 1, 2**32, 2**64 - 1, 10**18]
    for num in values:
        assert int(to_base(num, b), b) == num


@pytest.mark.parametrize("b", range(2, 37))
def test_no_leading_zeros(b):
    for num in range(1, 500):
        result = to_base(num, b)
        assert result[0] != "0", f"leading zero for num={num}, b={b}: {result!r}"


@pytest.mark.parametrize("b", range(2, 37))
def test_only_valid_digits_for_base(b):
    allowed = set(DIGITS[:b])
    for num in range(1, 300):
        result = to_base(num, b)
        assert set(result) <= allowed, f"invalid digit for num={num}, b={b}: {result!r}"


def test_output_is_uppercase_only():
    for b in range(11, 37):
        for num in range(1, 200):
            result = to_base(num, b)
            assert result == result.upper()


def test_returns_str_type():
    assert isinstance(to_base(1, 2), str)
    assert isinstance(to_base(31, 16), str)
    assert isinstance(to_base(2**64 - 1, 36), str)


def test_result_is_non_empty_for_positive_input():
    for b in range(2, 37):
        for num in range(1, 50):
            assert to_base(num, b) != ""


@pytest.mark.parametrize("num", range(1, 1000))
def test_matches_stdlib_binary_octal_hex(num):
    assert to_base(num, 2) == format(num, "b")
    assert to_base(num, 8) == format(num, "o")
    assert to_base(num, 16) == format(num, "X")


def test_example_from_specification():
    assert to_base(31, 16) == "1F"


def test_consistency_between_adjacent_values():
    # Consecutive integers in base 36 must increase in the value they encode.
    for num in range(1, 500):
        assert int(to_base(num, 36), 36) + 1 == int(to_base(num + 1, 36), 36)


def test_out_of_range_base_is_rejected():
    # Precondition is 2 <= b <= 36. For b=37, num=36 the digit 36 has no symbol,
    # so the implementation must fail loudly rather than return a wrong string.
    with pytest.raises((IndexError, ValueError)):
        to_base(36, 37)
