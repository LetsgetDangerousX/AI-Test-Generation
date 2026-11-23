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
        (0b10101010, 4),
        (0b11011011, 6),
        (2**31 - 1, 31),
        (2**31, 1),
        (2**32 - 1, 32),
        (2**32, 1),
        (2**63 - 1, 63),
        (2**64 - 1, 64),
        (2**64, 1),
        (2**100, 1),
        (2**100 - 1, 100),
        (2**100 + 1, 2),
    ],
)
def test_bitcount_values(n, expected):
    assert bitcount(n) == expected


@pytest.mark.parametrize("k", list(range(0, 70)))
def test_power_of_two_has_one_bit(k):
    assert bitcount(2**k) == 1


@pytest.mark.parametrize("k", list(range(0, 70)))
def test_all_ones(k):
    assert bitcount(2**k - 1) == k


@pytest.mark.parametrize("k", list(range(1, 40)))
def test_power_of_two_minus_one_plus_top_bit(k):
    # 2**k + (2**k - 1) = 2**(k+1) - 1 -> k+1 ones
    assert bitcount(2**k + 2**k - 1) == k + 1


@pytest.mark.parametrize("n", list(range(0, 300)))
def test_matches_bin_count(n):
    assert bitcount(n) == bin(n).count("1")


def test_alternating_pattern_large():
    n = int("10" * 40, 2)
    assert bitcount(n) == 40


def test_returns_int():
    assert isinstance(bitcount(5), int)


def test_does_not_mutate_semantics_repeat_calls():
    assert bitcount(255) == 8
    assert bitcount(255) == 8


def test_non_int_raises():
    with pytest.raises(TypeError):
        bitcount("abc")


def test_none_raises():
    with pytest.raises(TypeError):
        bitcount(None)


def test_float_raises():
    with pytest.raises(TypeError):
        bitcount(1.5)
