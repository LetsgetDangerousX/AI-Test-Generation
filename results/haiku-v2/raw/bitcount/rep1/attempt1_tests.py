import random

import pytest
from bitcount import bitcount


# Specification examples
def test_spec_example_127():
    assert bitcount(127) == 7


def test_spec_example_128():
    assert bitcount(128) == 1


def test_zero_returns_zero():
    assert bitcount(0) == 0


# Single set bits at a range of positions, including large ones
@pytest.mark.parametrize("k", [0, 1, 2, 7, 8, 15, 16, 31, 32, 63, 64, 100, 255, 1000])
def test_single_bit_is_one(k):
    assert bitcount(1 << k) == 1


# 2**k - 1 has exactly k set bits
@pytest.mark.parametrize("k", [1, 2, 3, 7, 8, 9, 16, 31, 32, 33, 63, 64, 65, 128, 300])
def test_all_ones_mask_has_k_bits(k):
    assert bitcount((1 << k) - 1) == k


# Exhaustive check of every value in a small range against the reference
def test_exhaustive_small_range_matches_reference():
    for n in range(0, 4096):
        assert bitcount(n) == bin(n).count("1"), n


# Deterministic pseudo-random checks against the reference, fixed seed
@pytest.mark.parametrize("width", [8, 16, 32, 64, 96, 128, 257])
def test_seeded_random_values_match_reference(width):
    rng = random.Random(20240601 + width)
    for _ in range(200):
        n = rng.getrandbits(width)
        assert bitcount(n) == bin(n).count("1"), n


# Known popcounts for specific values
@pytest.mark.parametrize(
    "n, expected",
    [
        (1, 1),
        (2, 1),
        (3, 2),
        (5, 2),
        (6, 2),
        (7, 3),
        (9, 2),
        (11, 3),
        (13, 3),
        (14, 3),
        (15, 4),
        (21, 3),
        (31, 5),
        (63, 6),
        (85, 4),
        (170, 4),
        (255, 8),
        (511, 9),
        (1023, 10),
        (0x5555, 8),
        (0xAAAA, 8),
        (0x0F0F0F0F, 16),
        (0xF0F0F0F0, 16),
        (0x5555555555555555, 32),
        (0xAAAAAAAAAAAAAAAA, 32),
        ((1 << 64) - 1, 64),
        ((1 << 64) + ((1 << 64) - 1), 65),
    ],
)
def test_known_values(n, expected):
    assert bitcount(n) == expected


# Boundary values around word sizes: 2**k - 1 and 2**k
@pytest.mark.parametrize("k", [8, 16, 31, 32, 63, 64, 128])
def test_word_boundaries(k):
    assert bitcount((1 << k) - 1) == k
    assert bitcount(1 << k) == 1
    assert bitcount(1 << k | 1) == 2


# Arbitrary precision: results must not be truncated to a machine word
@pytest.mark.parametrize(
    "n, expected",
    [
        ((1 << 1000) - 1, 1000),
        ((1 << 500) + (1 << 250) + 1, 3),
        ((1 << 200) | (1 << 3), 2),
        ((1 << 129) - (1 << 64), 65),
    ],
)
def test_arbitrary_precision(n, expected):
    assert bitcount(n) == expected


# Shifting left does not change the count
@pytest.mark.parametrize("n", [1, 3, 5, 127, 1000, 0xDEADBEEF])
@pytest.mark.parametrize("shift", [1, 2, 7, 31, 64, 200])
def test_left_shift_preserves_count(n, shift):
    assert bitcount(n << shift) == bitcount(n)


# Within a w-bit window, the count of a value and its complement sum to w
@pytest.mark.parametrize("width", [1, 4, 8, 16, 33, 64])
def test_complement_within_width(width):
    mask = (1 << width) - 1
    rng = random.Random(width)
    for _ in range(50):
        n = rng.getrandbits(width)
        assert bitcount(n) + bitcount(mask ^ n) == width


# Clearing the lowest set bit reduces the count by exactly one
@pytest.mark.parametrize("n", [1, 6, 12, 128, 1000, (1 << 70) | 5])
def test_clearing_lowest_set_bit_decrements(n):
    assert bitcount(n & (n - 1)) == bitcount(n) - 1


# Setting a clear bit increases the count by exactly one
@pytest.mark.parametrize("n", [0, 2, 8, 6, 100, 1000])
def test_setting_clear_bit_increments(n):
    for bit in range(64):
        if not (n >> bit) & 1:
            assert bitcount(n | (1 << bit)) == bitcount(n) + 1
            break


# Disjoint OR is additive
@pytest.mark.parametrize(
    "a, b",
    [
        (0, 0),
        (1, 2),
        (0b1011, 0b0100),
        (0xFF, 0xFF00),
        (1 << 70, (1 << 35) - 1),
    ],
)
def test_disjoint_or_is_additive(a, b):
    assert a & b == 0
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


# Result is a plain non-negative int, not a bool
@pytest.mark.parametrize("n", [0, 1, 2, 127, 128, 255, 1 << 40])
def test_return_type_is_int(n):
    result = bitcount(n)
    assert type(result) is int
    assert result >= 0


# Non-integer inputs that Python's bitwise operators reject
def test_float_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount(3.0)


def test_string_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount("7")


def test_bytes_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount(b"\x07")


def test_list_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount([7])
