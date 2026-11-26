import pytest
from bitcount import bitcount


# Spec examples
def test_spec_example_127():
    assert bitcount(127) == 7


def test_spec_example_128():
    assert bitcount(128) == 1


# Zero edge case
def test_zero_returns_zero():
    assert bitcount(0) == 0


# Powers of two have exactly one bit set
@pytest.mark.parametrize("exp", list(range(0, 64)))
def test_powers_of_two_have_one_bit(exp):
    assert bitcount(1 << exp) == 1


# Values of the form 2^k - 1 have k bits set
@pytest.mark.parametrize("k", list(range(1, 64)))
def test_all_ones_mask(k):
    assert bitcount((1 << k) - 1) == k


# Small known values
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
        (42, 3),
        (85, 4),
        (170, 4),
        (255, 8),
        (256, 1),
        (257, 2),
        (511, 9),
        (512, 1),
        (1023, 10),
        (1024, 1),
        (65535, 16),
        (65536, 1),
        (0xAAAA, 8),
        (0x5555, 8),
        (0xF0F0, 8),
        (0x0F0F, 8),
    ],
)
def test_known_values(n, expected):
    assert bitcount(n) == expected


# Boundary values around 32-bit and 64-bit limits
def test_2_pow_32_minus_1():
    assert bitcount(2**32 - 1) == 32


def test_2_pow_32():
    assert bitcount(2**32) == 1


def test_2_pow_32_plus_1():
    assert bitcount(2**32 + 1) == 2


def test_2_pow_63_minus_1():
    assert bitcount(2**63 - 1) == 63


def test_2_pow_63():
    assert bitcount(2**63) == 1


def test_2_pow_64_minus_1():
    assert bitcount(2**64 - 1) == 64


def test_2_pow_64():
    assert bitcount(2**64) == 1


def test_2_pow_64_plus_1():
    assert bitcount(2**64 + 1) == 2


# Arbitrary-precision integers well beyond machine word size
def test_very_large_all_ones_128():
    assert bitcount((1 << 128) - 1) == 128


def test_very_large_all_ones_200():
    assert bitcount((1 << 200) - 1) == 200


def test_very_large_single_bit_1000():
    assert bitcount(1 << 1000) == 1


def test_very_large_sparse_value():
    n = (1 << 500) | (1 << 250) | (1 << 3) | 1
    assert bitcount(n) == 4


def test_very_large_alternating_pattern():
    # 0b1010... with 100 one-bits across 200 positions
    n = int("10" * 100, 2)
    assert bitcount(n) == 100


# Alternating and structured patterns at various widths
@pytest.mark.parametrize("width", [8, 16, 32, 64])
def test_alternating_bits_pattern(width):
    n = int("10" * (width // 2), 2)
    assert bitcount(n) == width // 2


@pytest.mark.parametrize("width", [8, 16, 32, 64])
def test_alternating_bits_pattern_shifted(width):
    n = int("01" * (width // 2), 2)
    assert bitcount(n) == width // 2


# Consistency with bin() for a deterministic range of inputs
def test_matches_bin_count_for_range():
    for n in range(0, 2048):
        assert bitcount(n) == bin(n).count("1"), f"mismatch at {n}"


def test_matches_bin_count_for_large_range_sample():
    # Deterministic sample: multiplicative stepping, no randomness
    value = 1
    for _ in range(500):
        value = (value * 6364136223846793005 + 1442695040888963407) % (1 << 96)
        assert bitcount(value) == bin(value).count("1"), f"mismatch at {value}"


# Monotonicity/relational properties
def test_adding_disjoint_bits_adds_counts():
    a = 0b1010_1010
    b = 0b0101_0101
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


@pytest.mark.parametrize("n", [1, 2, 3, 7, 100, 1000, 2**40 + 12345])
def test_shift_left_preserves_count(n):
    assert bitcount(n << 17) == bitcount(n)


@pytest.mark.parametrize("n", [1, 2, 3, 7, 100, 1000, 2**40 + 12345])
def test_shift_right_drops_trailing_zeros_only(n):
    # Shifting right by the number of trailing zeros keeps the count.
    trailing = (n & -n).bit_length() - 1
    assert bitcount(n >> trailing) == bitcount(n)


@pytest.mark.parametrize("n", [1, 6, 12, 100, 2**20 + 6])
def test_xor_with_self_is_zero(n):
    assert bitcount(n ^ n) == 0


@pytest.mark.parametrize("n", [1, 6, 12, 100, 2**20 + 6])
def test_count_of_n_and_complement_sums_to_width(n):
    width = 64
    mask = (1 << width) - 1
    assert bitcount(n) + bitcount(mask ^ n) == width


# Each clearing of lowest set bit reduces count by exactly one
@pytest.mark.parametrize("n", [5, 12, 255, 1 << 40 | 3])
def test_clearing_lowest_set_bit_reduces_count_by_one(n):
    assert bitcount(n & (n - 1)) == bitcount(n) - 1


# Result type and sign behavior
def test_returns_int_type():
    assert type(bitcount(12345)) is int


def test_returns_int_type_for_zero():
    assert type(bitcount(0)) is int


def test_result_is_nonnegative():
    for n in range(0, 300):
        assert bitcount(n) >= 0


# Bool inputs behave as 0/1 integers
def test_bool_false_is_zero():
    assert bitcount(False) == 0


def test_bool_true_is_one():
    assert bitcount(True) == 1


# Count is bounded by bit length
@pytest.mark.parametrize("n", [1, 5, 255, 256, 12345, 2**70 + 999])
def test_count_bounded_by_bit_length(n):
    assert bitcount(n) <= n.bit_length()
    assert bitcount(n) >= 1


# Exact bit length equals count when all bits up to top are set
@pytest.mark.parametrize("k", [1, 2, 8, 31, 64, 100])
def test_count_equals_bit_length_when_all_ones(k):
    n = (1 << k) - 1
    assert bitcount(n) == n.bit_length() == k
