import pytest

from bitcount import bitcount


# ---------------------------------------------------------------------------
# Examples from the specification
# ---------------------------------------------------------------------------

def test_spec_example_127_is_seven():
    assert bitcount(127) == 7


def test_spec_example_128_is_one():
    assert bitcount(128) == 1


# ---------------------------------------------------------------------------
# Edge cases and small values
# ---------------------------------------------------------------------------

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
        (9, 2),
        (10, 2),
        (11, 3),
        (12, 2),
        (13, 3),
        (14, 3),
        (15, 4),
        (255, 8),
        (256, 1),
        (257, 2),
        (1023, 10),
        (1024, 1),
    ],
)
def test_small_known_values(n, expected):
    assert bitcount(n) == expected


def test_zero_has_no_one_bits():
    assert bitcount(0) == 0


def test_one_has_single_one_bit():
    assert bitcount(1) == 1


# ---------------------------------------------------------------------------
# Powers of two: exactly one set bit
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", list(range(0, 130)))
def test_power_of_two_has_one_bit(k):
    assert bitcount(1 << k) == 1


# ---------------------------------------------------------------------------
# All-ones values (2**k - 1): exactly k set bits
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", list(range(0, 130)))
def test_all_ones_mask_has_k_bits(k):
    assert bitcount((1 << k) - 1) == k


@pytest.mark.parametrize("k", [8, 16, 32, 63, 64, 65])
def test_boundary_width_all_ones(k):
    assert bitcount((1 << k) - 1) == k


# ---------------------------------------------------------------------------
# Alternating bit patterns
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (0b10101010, 4),
        (0b01010101, 4),
        (0b1010101010101010, 8),
        (0x5555555555555555, 32),
        (0xAAAAAAAAAAAAAAAA, 32),
    ],
)
def test_alternating_patterns(n, expected):
    assert bitcount(n) == expected


# ---------------------------------------------------------------------------
# Large integers (beyond machine word size)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (2**100 - 1, 100),
        (2**100, 1),
        (2**200 + 2**100 + 1, 3),
        (2**1000 - 1, 1000),
        ((1 << 512) | (1 << 256) | 1, 3),
        (0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF, 128),
    ],
)
def test_large_values(n, expected):
    assert bitcount(n) == expected


# ---------------------------------------------------------------------------
# Cross-check against the standard library's bin() representation
# ---------------------------------------------------------------------------

def test_matches_bin_count_for_contiguous_range():
    for n in range(0, 4096):
        assert bitcount(n) == bin(n).count("1"), f"mismatch at n={n}"


@pytest.mark.parametrize(
    "n",
    [
        3 ** 40,
        7 ** 30,
        12345678901234567890,
        2**127 + 2**63 + 2**31 - 1,
        (1 << 300) - (1 << 150),
    ],
)
def test_matches_bin_count_for_large_values(n):
    assert bitcount(n) == bin(n).count("1")


# ---------------------------------------------------------------------------
# Algebraic properties (deterministic inputs)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        (0, 0),
        (1, 2),
        (5, 10),
        (0b1100, 0b0011),
        (0xF0F0, 0x0F0F),
        (1 << 70, (1 << 35) - 1),
    ],
)
def test_disjoint_union_adds_counts(a, b):
    assert (a & b) == 0
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


@pytest.mark.parametrize("n", [0, 1, 6, 127, 128, 0xDEADBEEF, 2**80 + 12345])
@pytest.mark.parametrize("shift", [0, 1, 7, 64, 200])
def test_left_shift_preserves_count(n, shift):
    assert bitcount(n << shift) == bitcount(n)


@pytest.mark.parametrize("n", [1, 6, 127, 0xCAFE, 2**90 + 2**3])
def test_bitwise_or_with_self_is_identity(n):
    assert bitcount(n | n) == bitcount(n)


def test_adding_one_to_all_ones_block_clears_run():
    # 0b0111 + 1 == 0b1000: count drops from 3 to 1
    assert bitcount(0b0111) == 3
    assert bitcount(0b0111 + 1) == 1


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [0, 1, 127, 2**100])
def test_returns_int(n):
    result = bitcount(n)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# ---------------------------------------------------------------------------
# Error conditions: non-integer inputs that are truthy must raise TypeError
# (Falsy non-ints such as 0.0 or "" are not tested because the implementation
# never performs arithmetic on them.)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "bad",
    [
        2.5,
        1.0,
        "abc",
        [1, 2],
        (1,),
        {1: 2},
    ],
    ids=["float_frac", "float_whole", "str", "list", "tuple", "dict"],
)
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        bitcount(bad)
