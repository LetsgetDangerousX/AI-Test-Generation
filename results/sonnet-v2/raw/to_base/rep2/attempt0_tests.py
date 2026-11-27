import string

import pytest

from to_base import to_base

ALPHABET = string.digits + string.ascii_uppercase
ALL_BASES = list(range(2, 37))


def test_spec_example():
    assert to_base(31, 16) == "1F"


@pytest.mark.parametrize(
    "num, base, expected",
    [
        (1, 2, "1"),
        (2, 2, "10"),
        (3, 2, "11"),
        (5, 2, "101"),
        (6, 2, "110"),
        (8, 2, "1000"),
        (255, 2, "11111111"),
        (256, 2, "100000000"),
        (5, 3, "12"),
        (7, 3, "21"),
        (8, 8, "10"),
        (64, 8, "100"),
        (83, 8, "123"),
        (7, 10, "7"),
        (10, 10, "10"),
        (1234567890, 10, "1234567890"),
        (1000, 10, "1000"),
        (10, 11, "A"),
        (11, 11, "10"),
        (10, 16, "A"),
        (15, 16, "F"),
        (16, 16, "10"),
        (255, 16, "FF"),
        (256, 16, "100"),
        (4096, 16, "1000"),
        (48879, 16, "BEEF"),
        (3735928559, 16, "DEADBEEF"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (37, 36, "11"),
        (71, 36, "1Z"),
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
    assert to_base(base - 1, base) == ALPHABET[base - 1]


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_itself_is_one_zero(base):
    assert to_base(base, base) == "10"


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_plus_one_is_one_one(base):
    assert to_base(base + 1, base) == "11"


@pytest.mark.parametrize("base", ALL_BASES)
def test_largest_two_digit_value(base):
    top = ALPHABET[base - 1]
    assert to_base(base * base - 1, base) == top + top


@pytest.mark.parametrize("base", ALL_BASES)
def test_base_squared(base):
    assert to_base(base * base, base) == "100"


@pytest.mark.parametrize("digit", range(1, 36))
def test_each_digit_symbol_in_base_36(digit):
    assert to_base(digit, 36) == ALPHABET[digit]


@pytest.mark.parametrize("base", ALL_BASES)
def test_round_trip_small_numbers(base):
    for num in range(1, 1500):
        result = to_base(num, base)
        assert int(result, base) == num
        assert not result.startswith("0")
        assert set(result) <= set(ALPHABET[:base])


@pytest.mark.parametrize("base", ALL_BASES)
def test_large_power_is_exact(base):
    assert to_base(base ** 50, base) == "1" + "0" * 50


@pytest.mark.parametrize("base", ALL_BASES)
def test_large_all_max_digits_is_exact(base):
    assert to_base(base ** 50 - 1, base) == ALPHABET[base - 1] * 50


def test_very_large_binary():
    assert to_base(2 ** 100 + 1, 2) == "1" + "0" * 99 + "1"


def test_returns_string():
    assert isinstance(to_base(42, 7), str)
