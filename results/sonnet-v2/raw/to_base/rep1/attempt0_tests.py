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
        (10, 2, "1010"),
        (255, 2, "11111111"),
        (256, 2, "100000000"),
        (5, 3, "12"),
        (100, 3, "10201"),
        (100, 7, "202"),
        (64, 8, "100"),
        (83, 8, "123"),
        (7, 10, "7"),
        (10, 10, "10"),
        (12345, 10, "12345"),
        (1000001, 10, "1000001"),
        (10, 11, "A"),
        (10, 16, "A"),
        (15, 16, "F"),
        (16, 16, "10"),
        (255, 16, "FF"),
        (4096, 16, "1000"),
        (3735928559, 16, "DEADBEEF"),
        (123456789, 16, "75BCD15"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (37, 36, "11"),
        (1000, 36, "RS"),
        (1295, 36, "ZZ"),
        (1296, 36, "100"),
    ],
)
def test_known_conversions(num, base, expected):
    assert to_base(num, base) == expected


@pytest.mark.parametrize("num", range(1, 36))
def test_every_single_digit_in_base_36(num):
    assert to_base(num, 36) == DIGITS[num]


@pytest.mark.parametrize("base", ALL_BASES)
def test_one_is_one_in_every_base(base):
    assert to_base(1, base) == "1"


@pytest.mark.parametrize("base", ALL_BASES)
def test_largest_single_digit(base):
    assert to_base(base - 1, base) == DIGITS[base - 1]


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_itself_is_ten(base):
    assert to_base(base, base) == "10"


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_plus_one_is_eleven(base):
    assert to_base(base + 1, base) == "11"


@pytest.mark.parametrize("base", ALL_BASES)
def test_largest_two_digit_number(base):
    assert to_base(base * base - 1, base) == DIGITS[base - 1] * 2


@pytest.mark.parametrize("base", ALL_BASES)
def test_smallest_three_digit_number(base):
    assert to_base(base * base, base) == "100"


@pytest.mark.parametrize("base", ALL_BASES)
def test_digit_order_is_most_significant_first(base):
    num = 1 * base**2 + 0 * base + (base - 1)
    assert to_base(num, base) == "10" + DIGITS[base - 1]


def test_large_power_of_two():
    assert to_base(2**100, 2) == "1" + "0" * 100


def test_large_all_ones():
    assert to_base(2**100 - 1, 2) == "1" * 100


def test_large_number_base_36():
    assert to_base(36**30 - 1, 36) == "Z" * 30


def test_large_number_keeps_integer_precision():
    assert to_base(10**30 + 1, 10) == "1" + "0" * 29 + "1"


@pytest.mark.parametrize("base", ALL_BASES)
def test_round_trip_with_int(base):
    for num in range(1, 500):
        result = to_base(num, base)
        assert int(result, base) == num
        assert result == result.upper()
        assert not result.startswith("0")


def test_return_type_is_str():
    assert isinstance(to_base(42, 5), str)


def test_repeated_calls_are_independent():
    assert to_base(31, 16) == "1F"
    assert to_base(31, 16) == "1F"
