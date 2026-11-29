import pytest
from bitcount import bitcount


# Known values from the specification
def test_spec_example_127():
    assert bitcount(127) == 7


def test_spec_example_128():
    assert bitcount(128) == 1


# Zero edge case
def test_zero_returns_zero():
    assert bitcount(0) == 0


# Powers of two each have exactly one set bit
@pytest.mark.parametrize("k", list(range(0, 64)))
def test_powers_of_two_have_one_bit(k):
    assert bitcount(1 << k) == 1


# All-ones values: 2**k - 1 has exactly k set bits
@pytest.mark.parametrize("k", list(range(1, 65)))
def test_all_ones_mask(k):
    assert bitcount((1 << k) - 1) == k


# Small values with known popcounts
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
        (17, 2),
        (21, 3),
        (31, 5),
        (32, 1),
        (63, 6),
        (64, 1),
        (85, 4),    # 0b1010101
        (170, 4),   # 0b10101010
        (255, 8),
        (256, 1),
        (511, 9),
        (1023, 10),
    ],
)
def test_known_small_values(n, expected):
    assert bitcount(n) == expected


# Values that are one less than a power of two, and one more
@pytest.mark.parametrize("k", list(range(1, 32)))
def test_power_of_two_minus_one_and_plus_one(k):
    p = 1 << k
    assert bitcount(p - 1) == k
    assert bitcount(p + 1) == 2


# Alternating bit patterns
@pytest.mark.parametrize(
    "n, expected",
    [
        (0x5555, 8),
        (0xAAAA, 8),
        (0x5555555555555555, 32),
        (0xAAAAAAAAAAAAAAAA, 32),
        (0x0F0F0F0F, 16),
        (0xF0F0F0F0, 16),
    ],
)
def test_alternating_patterns(n, expected):
    assert bitcount(n) == expected


# Large values beyond 64 bits (Python ints are arbitrary precision)
@pytest.mark.parametrize(
    "n, expected",
    [
        (1 << 100, 1),
        ((1 << 100) - 1, 100),
        ((1 << 128) - 1, 128),
        ((1 << 200) | (1 << 3), 2),
        ((1 << 1000) - 1, 1000),
        ((1 << 500) + (1 << 250) + 1, 3),
    ],
)
def test_arbitrary_precision_values(n, expected):
    assert bitcount(n) == expected


# Matches bin().count('1') across a range of inputs
@pytest.mark.parametrize("n", list(range(0, 1025)))
def test_matches_reference_for_range(n):
    assert bitcount(n) == bin(n).count("1")


# Specific boundary values around 2**31, 2**32, 2**63, 2**64
@pytest.mark.parametrize(
    "n, expected",
    [
        ((1 << 31) - 1, 31),
        (1 << 31, 1),
        ((1 << 32) - 1, 32),
        (1 << 32, 1),
        ((1 << 63) - 1, 63),
        (1 << 63, 1),
        ((1 << 64) - 1, 64),
        (1 << 64, 1),
        ((1 << 64) + ((1 << 64) - 1), 65),
    ],
)
def test_word_boundaries(n, expected):
    assert bitcount(n) == expected


# Result is always a non-negative int
@pytest.mark.parametrize("n", [0, 1, 2, 127, 128, 255, 1 << 40])
def test_return_type_is_int(n):
    result = bitcount(n)
    assert isinstance(result, int)
    assert not isinstance(result, bool)
    assert result >= 0


# Monotonicity check on the set bits of a value: adding a new low bit
# that is currently clear increases the count by exactly one
@pytest.mark.parametrize("n", [0, 2, 4, 8, 6, 10, 100, 1000])
def test_adding_clear_bit_increments_count(n):
    base = bitcount(n)
    # find a clear bit position below 64
    for bit in range(64):
        if not (n >> bit) & 1:
            assert bitcount(n | (1 << bit)) == base + 1
            break


# Clearing a set bit decreases count by exactly one
@pytest.mark.parametrize("n", [1, 3, 7, 127, 128, 255, 1000, (1 << 70) | 5])
def test_clearing_set_bit_decrements_count(n):
    base = bitcount(n)
    lowest = n & -n
    assert bitcount(n & ~lowest) == base - 1


# Additivity over disjoint bit fields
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
    assert (a & b) == 0
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


# Error conditions: the spec says n is a nonnegative int.
# The implementation does not validate input, so these tests check
# the behavior of the current code for non-integer types that
# Python's bitwise operators reject.
def test_float_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount(3.0)


def test_string_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount("7")


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        bitcount(None)
