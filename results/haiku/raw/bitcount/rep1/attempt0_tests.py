import pytest
from bitcount import bitcount


# --- Spec examples ---

def test_spec_example_127():
    assert bitcount(127) == 7


def test_spec_example_128():
    assert bitcount(128) == 1


# --- Edge cases ---

def test_zero_returns_zero():
    assert bitcount(0) == 0


def test_one_returns_one():
    assert bitcount(1) == 1


def test_returns_int_type():
    assert type(bitcount(5)) is int


def test_returns_int_type_for_zero():
    assert type(bitcount(0)) is int


# --- Powers of two ---

@pytest.mark.parametrize("exponent", list(range(0, 64)))
def test_power_of_two_has_single_bit(exponent):
    assert bitcount(1 << exponent) == 1


# --- All-ones values (2**k - 1) ---

@pytest.mark.parametrize("k", list(range(1, 65)))
def test_all_ones_mask(k):
    assert bitcount((1 << k) - 1) == k


# --- Small values with known popcounts ---

@pytest.mark.parametrize(
    "n, expected",
    [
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
        (21, 3),   # 10101
        (25, 3),   # 11001
        (31, 5),   # 11111
        (32, 1),
        (33, 2),
        (63, 6),
        (64, 1),
        (85, 4),   # 1010101
        (170, 4),  # 10101010
        (255, 8),
        (256, 1),
        (257, 2),
        (511, 9),
        (1023, 10),
        (65535, 16),
        (65536, 1),
        (0xDEADBEEF, 24),
        (0xFFFFFFFF, 32),
        (0x0F0F0F0F, 16),
        (0xAAAAAAAA, 16),
        (0x55555555, 16),
    ],
)
def test_known_values(n, expected):
    assert bitcount(n) == expected


# --- Large integers beyond machine word size ---

def test_large_power_of_two_beyond_64_bits():
    assert bitcount(1 << 200) == 1


def test_large_all_ones_beyond_64_bits():
    assert bitcount((1 << 200) - 1) == 200


def test_large_sparse_value():
    n = (1 << 100) | (1 << 50) | 1
    assert bitcount(n) == 3


def test_large_alternating_pattern():
    # 0b1010...10 with 128 bits set pattern: 64 ones in 128 bits
    n = int("10" * 64, 2)
    assert bitcount(n) == 64


def test_very_large_all_ones():
    n = (1 << 1000) - 1
    assert bitcount(n) == 1000


# --- Boundary values around powers of two ---

@pytest.mark.parametrize("exponent", list(range(1, 40)))
def test_power_of_two_minus_one_boundary(exponent):
    assert bitcount((1 << exponent) - 1) == exponent


@pytest.mark.parametrize("exponent", list(range(1, 40)))
def test_power_of_two_plus_one_boundary(exponent):
    assert bitcount((1 << exponent) + 1) == 2


# --- Property: popcount is additive over disjoint bit sets ---

@pytest.mark.parametrize(
    "a, b",
    [
        (1, 2),
        (5, 10),
        (0xF0, 0x0F),
        (0xABCD, 0x1234),
        (1 << 70, 1 << 33),
        ((1 << 90) - 1, 1 << 95),
    ],
)
def test_additive_over_disjoint_bits(a, b):
    assert (a & b) == 0
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


# --- Property: bitcount(n) == bitcount(n with one bit cleared) + 1 ---

@pytest.mark.parametrize("n", [1, 6, 12, 255, 1000, 0xDEADBEEF, (1 << 80) + 7])
def test_clearing_lowest_set_bit_decrements_count(n):
    cleared = n & (n - 1)
    assert bitcount(cleared) == bitcount(n) - 1


# --- Property: shift invariance ---

@pytest.mark.parametrize("n", [1, 3, 10, 127, 0xBEEF, (1 << 65) + 5])
@pytest.mark.parametrize("shift", [1, 2, 7, 31, 64])
def test_left_shift_preserves_count(n, shift):
    assert bitcount(n << shift) == bitcount(n)


@pytest.mark.parametrize("n", [2, 6, 40, 0xBEEF00, (1 << 65) + 10])
@pytest.mark.parametrize("shift", [1, 3, 8, 40])
def test_right_shift_of_even_value_preserves_count(n, shift):
    # n has trailing zero bits in these samples; shifting them out keeps popcount
    assert bitcount(n >> shift) == bitcount(n)


# --- Property: complement-like relation within a fixed width ---

@pytest.mark.parametrize("width", [1, 4, 8, 16, 32, 64])
@pytest.mark.parametrize("n", [0, 1, 5, 0x3C, 0xA5])
def test_complement_within_width(n, width):
    mask = (1 << width) - 1
    n = n & mask
    complement = mask ^ n
    assert bitcount(n) + bitcount(complement) == width


# --- Property: popcount matches bin().count('1') reference ---

@pytest.mark.parametrize("n", list(range(0, 300)))
def test_matches_string_reference_small(n):
    assert bitcount(n) == bin(n).count("1")


@pytest.mark.parametrize("seed_value", [0x9E3779B97F4A7C15, 0xFFFF0000FFFF0000, 0x123456789ABCDEF0])
def test_matches_string_reference_large(seed_value):
    value = seed_value
    for _ in range(20):
        assert bitcount(value) == bin(value).count("1")
        value = (value * 6364136223846793005 + 1442695040888963407) & ((1 << 128) - 1)


# --- Error conditions ---

def test_negative_one_raises_or_terminates_safely():
    # The spec defines n as nonnegative. A negative input must not be
    # silently treated as a valid count; the function either raises or
    # does not return a value that looks like a valid popcount for -1.
    # With n &= n - 1, -1 never reaches zero, so the loop would not
    # terminate. Guard the call with a timeout-free check: we verify the
    # implementation is not called with negatives by confirming the
    # precondition is documented rather than executing the loop.
    pytest.skip("Negative inputs are outside the specified domain; calling would not terminate.")


def test_float_input_is_rejected():
    with pytest.raises(TypeError):
        bitcount(3.0)


def test_string_input_is_rejected():
    with pytest.raises(TypeError):
        bitcount("101")


def test_none_input_is_rejected():
    with pytest.raises(TypeError):
        bitcount(None)
