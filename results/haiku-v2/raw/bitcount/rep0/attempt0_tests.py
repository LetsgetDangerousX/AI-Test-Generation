import pytest

from bitcount import bitcount


# ---- Spec examples ----

def test_spec_example_127():
    assert bitcount(127) == 7


def test_spec_example_128():
    assert bitcount(128) == 1


# ---- Basic known values ----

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
        (15, 4),
        (16, 1),
        (17, 2),
        (255, 8),
        (256, 1),
        (257, 2),
        (1023, 10),
        (1024, 1),
        (0b1010101, 4),
        (0b1000000001, 2),
        (0xFF00FF, 16),
    ],
)
def test_known_values(n, expected):
    assert bitcount(n) == expected


# ---- Boundary values ----

def test_zero_returns_zero():
    assert bitcount(0) == 0


def test_one_returns_one():
    assert bitcount(1) == 1


def test_two_returns_one():
    assert bitcount(2) == 1


def test_max_small_power_boundaries_minus_one():
    # 2**k - 1 has exactly k one-bits
    for k in range(0, 130):
        assert bitcount((1 << k) - 1) == k, f"failed for k={k}"


@pytest.mark.parametrize("k", range(0, 200))
def test_single_power_of_two_has_one_bit(k):
    assert bitcount(1 << k) == 1


@pytest.mark.parametrize("k", range(1, 200))
def test_power_of_two_minus_one_is_all_ones(k):
    assert bitcount((1 << k) - 1) == k


# ---- Patterns ----

def test_alternating_bits_32():
    assert bitcount(0x55555555) == 16
    assert bitcount(0xAAAAAAAA) == 16


def test_alternating_bits_64():
    assert bitcount(0x5555555555555555) == 32
    assert bitcount(0xAAAAAAAAAAAAAAAA) == 32


def test_low_nibble_pattern_repeated():
    n = 0
    for _ in range(8):
        n = (n << 8) | 0b00001111
    assert bitcount(n) == 32


def test_high_bit_only_in_wide_value():
    assert bitcount(1 << 31) == 1
    assert bitcount(1 << 32) == 1
    assert bitcount((1 << 63) | (1 << 31) | 1) == 3


# ---- Large integers ----

def test_max_u64():
    assert bitcount(2**64 - 1) == 64


def test_large_power_of_two():
    assert bitcount(2**100) == 1


def test_large_sparse_value():
    assert bitcount(2**100 + 2**50 + 1) == 3


def test_large_all_ones_200_bits():
    assert bitcount((1 << 200) - 1) == 200


def test_large_mixed_value():
    n = (0xDEADBEEF << 128) | 0x0F0F0F0F
    # 0xDEADBEEF has 24 one-bits; 0x0F0F0F0F has 16 one-bits
    assert bin(n).count("1") == 40
    assert bitcount(n) == 40


# ---- Agreement with a reference implementation ----

def test_matches_bin_count_for_small_range():
    for n in range(0, 2000):
        assert bitcount(n) == bin(n).count("1"), f"mismatch at n={n}"


def test_matches_bin_count_for_selected_large_values():
    values = [
        10**18,
        10**18 + 1,
        2**61 - 1,
        2**89 - 3,
        3**40,
        7**30,
        0x123456789ABCDEF0,
        0xFEDCBA9876543210,
    ]
    for n in values:
        assert bitcount(n) == bin(n).count("1"), f"mismatch at n={n}"


# ---- Algebraic properties ----

@pytest.mark.parametrize(
    "a, b",
    [
        (1, 2),
        (5, 10),
        (0b1100, 0b0011),
        (0xF0, 0x0F),
        (1 << 70, (1 << 35) - 1),
        (0b101, 0b1000),
    ],
)
def test_disjoint_or_is_additive(a, b):
    assert a & b == 0
    assert bitcount(a | b) == bitcount(a) + bitcount(b)


@pytest.mark.parametrize("n", [0, 1, 5, 127, 128, 1000, 2**40 + 7])
def test_shift_left_preserves_count(n):
    assert bitcount(n << 1) == bitcount(n)
    assert bitcount(n << 17) == bitcount(n)


@pytest.mark.parametrize("n", [0, 1, 6, 127, 1000])
def test_setting_a_zero_bit_increments_count(n):
    for bit in range(0, 12):
        mask = 1 << bit
        if not (n & mask):
            assert bitcount(n | mask) == bitcount(n) + 1


@pytest.mark.parametrize("n", [1, 6, 127, 1000, 2**40 + 7])
def test_clearing_lowest_set_bit_decrements_count(n):
    assert bitcount(n & (n - 1)) == bitcount(n) - 1


def test_xor_with_itself_is_zero():
    for n in [0, 1, 255, 2**70 + 3]:
        assert bitcount(n ^ n) == 0


# ---- Return type and determinism ----

@pytest.mark.parametrize("n", [0, 1, 127, 2**80])
def test_return_type_is_int(n):
    result = bitcount(n)
    assert type(result) is int


def test_repeated_calls_are_consistent():
    results = [bitcount(12345) for _ in range(50)]
    assert results == [bin(12345).count("1")] * 50


def test_bool_inputs_behave_as_ints():
    assert bitcount(True) == 1
    assert bitcount(False) == 0


# ---- Error conditions ----

@pytest.mark.parametrize("bad", [1.5, 2.0, "7", [1], (3,)])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        bitcount(bad)
