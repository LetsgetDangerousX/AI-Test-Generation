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
def test_known_values(n, expected):
    assert bitcount(n) == expected


# Values of the form 2^k - 1 have exactly k one-bits
@pytest.mark.parametrize("k", list(range(1, 65)))
def test_all_ones_mask(k):
    assert bitcount((1 << k) - 1) == k


# Boundary values around powers of two
@pytest.mark.parametrize(
    "exp, expected",
    [
        (1, 1),   # 2 -> 10
        (2, 2),   # 3 -> 11 ... checked below via explicit values
    ],
)
def test_boundary_placeholder(exp, expected):
    # Sanity check that 2^exp - 1 has exp bits set
    assert bitcount((1 << exp) - 1) == exp


@pytest.mark.parametrize("k", list(range(1, 40)))
def test_power_of_two_minus_one_boundary(k):
    assert bitcount((1 << k) - 1) == k
    assert bitcount(1 << k) == 1


# Large values
def test_large_value_all_ones_64_bits():
    assert bitcount((1 << 64) - 1) == 64


def test_large_value_beyond_64_bits():
    n = (1 << 100) | (1 << 50) | 1
    assert bitcount(n) == 3


def test_large_power_of_two():
    assert bitcount(1 << 1000) == 1


def test_large_sparse_value():
    n = sum(1 << i for i in range(0, 500, 7))
    expected = len(range(0, 500, 7))
    assert bitcount(n) == expected


def test_large_dense_value():
    n = (1 << 300) - 1
    assert bitcount(n) == 300


# Alternating bit patterns
@pytest.mark.parametrize(
    "width, expected",
    [
        (2, 1),   # 01
        (4, 2),   # 0101
        (8, 4),   # 01010101
        (16, 8),
        (32, 16),
        (64, 32),
    ],
)
def test_alternating_pattern(width, expected):
    n = 0
    for i in range(0, width, 2):
        n |= 1 << i
    assert bitcount(n) == expected


# Bit count is invariant under shifting left and right
@pytest.mark.parametrize("n", [1, 5, 127, 128, 1000, 12345, 2**40 + 3])
@pytest.mark.parametrize("shift", [1, 3, 8, 17])
def test_shift_invariance(n, shift):
    expected = bitcount(n)
    assert bitcount(n << shift) == expected
    assert bitcount(n >> shift if n >> shift else n) == (expected if n >> shift else expected)


def test_shift_right_drops_only_low_bits():
    # 0b1011 has 3 bits; shifting right by 1 yields 0b101 with 2 bits
    assert bitcount(0b1011) == 3
    assert bitcount(0b1011 >> 1) == 2


# Invariance under bit complement within a fixed width
@pytest.mark.parametrize("width", [1, 4, 8, 16, 32])
def test_complement_within_width(width):
    mask = (1 << width) - 1
    for n in [0, 1, 5, mask, mask // 3]:
        assert bitcount(n) + bitcount(mask ^ n) == width


# Additivity over disjoint bits
@pytest.mark.parametrize(
    "a, b",
    [
        (1, 2),
        (5, 10),
        (0b1010, 0b0101),
        (0xF0, 0x0F),
        (1 << 40, 1 << 20),
        ((1 << 64) - 1, 1 << 100),
    ],
)
def test_disjoint_or_is_additive(a, b):
    assert (a & b) == 0
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


# Each set bit contributes exactly one to the count
@pytest.mark.parametrize("n", [1, 6, 42, 0xDEADBEEF, 2**31 - 1])
def test_matches_manual_bit_loop(n):
    expected = 0
    x = n
    while x:
        expected += x & 1
        x >>= 1
    assert bitcount(n) == expected


# Pure-int behavior: result is an int
@pytest.mark.parametrize("n", [0, 1, 127, 1 << 80])
def test_return_type_is_int(n):
    assert type(bitcount(n)) is int


# Counting is non-negative
@pytest.mark.parametrize("n", [0, 1, 2, 255, 1 << 70])
def test_result_non_negative(n):
    assert bitcount(n) >= 0


# Repeated calls are deterministic and do not mutate expectations
def test_repeated_calls_consistent():
    for _ in range(5):
        assert bitcount(127) == 7
        assert bitcount(128) == 1
        assert bitcount(0) == 0


# Nonnegative-only input: bool is an int subclass and behaves as 0/1
def test_bool_inputs():
    assert bitcount(True) == 1
    assert bitcount(False) == 0


# Error conditions: non-integer inputs should not silently succeed as bit counts
@pytest.mark.parametrize("bad", [1.0, "7", None, [1, 2]])
def test_non_int_input_raises(bad):
    with pytest.raises(TypeError):
        bitcount(bad)


# Negative inputs are outside the spec; the implementation loops forever
# on negative numbers in Python because -1 & -2 never reaches 0.
# We verify the spec's domain boundary by ensuring nonnegative inputs work
# right up to the edge of the domain.
@pytest.mark.parametrize("n", [0, 1, 2**63 - 1, 2**63])
def test_nonnegative_domain_edges(n):
    expected = bin(n).count("1")
    assert bitcount(n) == expected
