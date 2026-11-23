import pytest
from bitcount import bitcount


@pytest.mark.parametrize("n,expected", [
    (0, 0),
    (1, 1),
    (2, 1),
    (3, 2),
    (4, 1),
    (5, 2),
    (6, 2),
    (7, 3),
    (8, 1),
    (15, 4),
    (16, 1),
    (127, 7),
    (128, 1),
    (255, 8),
    (256, 1),
    (1023, 10),
    (1024, 1),
    (0b10101010, 4),
    (0b11011011, 6),
    (0xFFFF, 16),
    (0x8000, 1),
    (2**31 - 1, 31),
    (2**31, 1),
    (2**32 - 1, 32),
    (2**32, 1),
    (2**63 - 1, 63),
    (2**64 - 1, 64),
    (2**64, 1),
    (2**100, 1),
    (2**100 - 1, 100),
    (2**200 + 2**100 + 1, 3),
])
def test_bitcount_values(n, expected):
    assert bitcount(n) == expected


@pytest.mark.parametrize("k", range(0, 70))
def test_power_of_two_has_one_bit(k):
    assert bitcount(2**k) == 1


@pytest.mark.parametrize("k", range(1, 70))
def test_all_ones(k):
    assert bitcount(2**k - 1) == k


@pytest.mark.parametrize("n", [0, 1, 2, 3, 10, 99, 255, 1000, 65535, 123456789])
def test_matches_bin_count(n):
    assert bitcount(n) == bin(n).count("1")


def test_all_small_values_match_reference():
    for n in range(4096):
        assert bitcount(n) == bin(n).count("1")


def test_adjacent_values():
    assert bitcount(7) == 3
    assert bitcount(8) == 1
    assert bitcount(2**20 - 1) == 20
    assert bitcount(2**20) == 1


def test_returns_int():
    assert isinstance(bitcount(5), int)


def test_bool_input():
    assert bitcount(True) == 1
    assert bitcount(False) == 0
