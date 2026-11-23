import pytest
from bitcount import bitcount


@pytest.mark.parametrize(
    "n, expected",
    [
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
        (0b101010101010, 6),
        (0b110011001100, 6),
        (0xFFFF, 16),
        (0x10000, 1),
        (0xDEADBEEF, 24),
    ],
)
def test_known_values(n, expected):
    assert bitcount(n) == expected


@pytest.mark.parametrize("k", [0, 1, 7, 8, 15, 16, 31, 32, 63, 64, 100, 200])
def test_powers_of_two(k):
    assert bitcount(1 << k) == 1


@pytest.mark.parametrize("k", [1, 2, 7, 8, 16, 31, 32, 63, 64, 100, 200])
def test_all_ones(k):
    assert bitcount((1 << k) - 1) == k


@pytest.mark.parametrize("k", [1, 2, 8, 31, 32, 64, 100])
def test_power_of_two_minus_one_vs_power(k):
    assert bitcount((1 << k) + 1) == 2
    assert bitcount((1 << k) - 1) == k


def test_matches_bin_count_range():
    for n in range(2049):
        assert bitcount(n) == bin(n).count("1")


def test_large_sparse():
    n = (1 << 500) | (1 << 250) | 1
    assert bitcount(n) == 3


def test_alternating_large():
    n = int("10" * 50, 2)
    assert bitcount(n) == 50


def test_returns_int():
    assert isinstance(bitcount(5), int)


def test_does_not_mutate_semantics_repeat():
    assert bitcount(255) == bitcount(255) == 8
