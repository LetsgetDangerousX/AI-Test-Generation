import pytest

from bitcount import bitcount


@pytest.mark.parametrize(
    "n, expected",
    [
        (127, 7),
        (128, 1),
    ],
)
def test_spec_examples(n, expected):
    assert bitcount(n) == expected


def test_zero_has_no_one_bits():
    assert bitcount(0) == 0


@pytest.mark.parametrize(
    "n, expected",
    [
        (1, 1),
        (2, 1),
        (3, 2),
        (4, 1),
        (5, 2),
        (6, 2),
        (7, 3),
        (8, 1),
        (9, 2),
        (10, 2),
        (11, 3),
        (12, 2),
        (13, 3),
        (14, 3),
        (15, 4),
        (16, 1),
    ],
)
def test_small_values(n, expected):
    assert bitcount(n) == expected


@pytest.mark.parametrize("exponent", [0, 1, 7, 8, 15, 16, 31, 32, 63, 64, 100, 1000])
def test_power_of_two_has_one_bit(exponent):
    assert bitcount(1 << exponent) == 1


@pytest.mark.parametrize("width", [1, 2, 7, 8, 15, 16, 31, 32, 63, 64, 100, 1000])
def test_all_ones_has_width_bits(width):
    assert bitcount((1 << width) - 1) == width


@pytest.mark.parametrize("exponent", [1, 8, 32, 64, 200])
def test_power_of_two_plus_one_has_two_bits(exponent):
    assert bitcount((1 << exponent) + 1) == 2


@pytest.mark.parametrize(
    "n, expected",
    [
        (0b10101010, 4),
        (0b01010101, 4),
        (0b11110000, 4),
        (0b10000001, 2),
        (0b1011011101111, 10),
        (0xFFFF0000, 16),
        (0xDEADBEEF, 24),
        (1000000, 7),
    ],
)
def test_mixed_bit_patterns(n, expected):
    assert bitcount(n) == expected


def test_matches_binary_string_for_range():
    actual = [bitcount(n) for n in range(2048)]
    expected = [bin(n).count("1") for n in range(2048)]
    assert actual == expected


def test_large_alternating_pattern():
    n = int("10" * 500, 2)
    assert bitcount(n) == 500


def test_sparse_large_number():
    n = (1 << 500) | (1 << 250) | 1
    assert bitcount(n) == 3


def test_result_is_int():
    assert type(bitcount(255)) is int


def test_repeated_calls_are_independent():
    assert bitcount(7) == 3
    assert bitcount(7) == 3
    assert bitcount(0) == 0
