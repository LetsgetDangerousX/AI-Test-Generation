import string

import pytest

from to_base import to_base

DIGITS = string.digits + string.ascii_uppercase
ALL_BASES = range(2, 37)


def test_spec_example():
    assert to_base(31, 16) == "1F"


@pytest.mark.parametrize(
    "num, base, expected",
    [
        (1, 2, "1"),
        (2, 2, "10"),
        (3, 2, "11"),
        (10, 2, "1010"),
        (8, 2, "1000"),
        (100, 3, "10201"),
        (100, 7, "202"),
        (8, 8, "10"),
        (1000, 8, "1750"),
        (9, 10, "9"),
        (10, 10, "10"),
        (1234567890, 10, "1234567890"),
        (10, 11, "A"),
        (10, 16, "A"),
        (15, 16, "F"),
        (16, 16, "10"),
        (255, 16, "FF"),
        (256, 16, "100"),
        (4097, 16, "1001"),
        (3735928559, 16, "DEADBEEF"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (100, 36, "2S"),
        (1295, 36, "ZZ"),
        (1296, 36, "100"),
    ],
)
def test_known_conversions(num, base, expected):
    assert to_base(num, base) == expected


@pytest.mark.parametrize("base", ALL_BASES)
def test_one_in_every_base(base):
    assert to_base(1, base) == "1"


@pytest.mark.parametrize("base", ALL_BASES)
def test_largest_single_digit(base):
    assert to_base(base - 1, base) == DIGITS[base - 1]


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_itself_is_one_zero(base):
    assert to_base(base, base) == "10"


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_plus_one(base):
    assert to_base(base + 1, base) == "11"


@pytest.mark.parametrize("base", ALL_BASES)
def test_largest_two_digit_value(base):
    assert to_base(base * base - 1, base) == DIGITS[base - 1] * 2


@pytest.mark.parametrize("base", ALL_BASES)
def test_smallest_three_digit_value(base):
    assert to_base(base * base, base) == "100"


@pytest.mark.parametrize("value", range(1, 36))
def test_every_single_digit_in_base_36(value):
    assert to_base(value, 36) == DIGITS[value]


def test_all_nonzero_digits_in_order():
    expected = DIGITS[1:]
    assert to_base(int(expected, 36), 36) == expected


def test_large_power_of_two():
    assert to_base(2**100, 2) == "1" + "0" * 100


def test_large_all_ones():
    assert to_base(2**100 - 1, 2) == "1" * 100


def test_large_decimal_keeps_precision():
    assert to_base(123456789012345678901234567890, 10) == (
        "123456789012345678901234567890"
    )


def test_large_base_36():
    assert to_base(36**25 - 1, 36) == "Z" * 25


@pytest.mark.parametrize("base", ALL_BASES)
def test_round_trip_for_many_values(base):
    for num in range(1, 500):
        result = to_base(num, base)
        assert int(result, base) == num
        assert not result.startswith("0")
        assert set(result) <= set(DIGITS[:base])


def test_repeated_calls_are_independent():
    assert to_base(255, 16) == "FF"
    assert to_base(255, 16) == "FF"
    assert to_base(5, 2) == "101"
