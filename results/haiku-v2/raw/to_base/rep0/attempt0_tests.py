import string

import pytest

from to_base import to_base


ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# --- Spec example and simple known values ---

def test_spec_example_31_base_16():
    assert to_base(31, 16) == "1F"


@pytest.mark.parametrize(
    "num, b, expected",
    [
        (1, 2, "1"),
        (2, 2, "10"),
        (3, 2, "11"),
        (5, 2, "101"),
        (255, 2, "11111111"),
        (255, 16, "FF"),
        (255, 10, "255"),
        (10, 16, "A"),
        (100, 8, "144"),
        (9, 8, "11"),
        (8, 8, "10"),
        (7, 8, "7"),
        (3, 3, "10"),
        (16, 16, "10"),
        (4095, 16, "FFF"),
        (4096, 16, "1000"),
        (1000, 10, "1000"),
        (12345, 10, "12345"),
        (0x1A2B3C, 16, "1A2B3C"),
        (0xDEADBEEF, 16, "DEADBEEF"),
    ],
)
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


# --- Base 36 digit boundaries ---

@pytest.mark.parametrize(
    "num, expected",
    [
        (0 + 1, "1"),
        (9, "9"),
        (10, "A"),
        (25, "P"),
        (35, "Z"),
    ],
)
def test_base36_single_digits(num, expected):
    assert to_base(num, 36) == expected


def test_base36_wraps_to_two_digits_at_36():
    assert to_base(36, 36) == "10"


def test_base36_two_max_digits():
    assert to_base(1295, 36) == "ZZ"  # 36**2 - 1


def test_base36_three_max_digits():
    assert to_base(46655, 36) == "ZZZ"  # 36**3 - 1


def test_base36_first_power_past_boundary():
    assert to_base(46656, 36) == "1000"  # 36**3


def test_base36_alphabet_mapping_for_every_digit():
    for i in range(1, 36):
        assert to_base(i, 36) == ALPHABET[i]


def test_base26_uses_only_first_26_letters():
    assert to_base(25, 26) == "P"
    assert to_base(26, 26) == "10"
    assert to_base(26 * 26 - 1, 26) == "PP"


# --- Single-digit results for num < b ---

@pytest.mark.parametrize("b", range(2, 37))
def test_one_returns_one_in_every_base(b):
    assert to_base(1, b) == "1"


@pytest.mark.parametrize("b", range(2, 37))
def test_num_equal_to_base_returns_10(b):
    assert to_base(b, b) == "10"


@pytest.mark.parametrize("b", range(2, 37))
def test_num_below_base_is_single_digit(b):
    for n in range(1, b):
        result = to_base(n, b)
        assert result == ALPHABET[n]
        assert len(result) == 1


@pytest.mark.parametrize("b", range(2, 37))
def test_base_minus_one_is_single_max_digit(b):
    assert to_base(b - 1, b) == ALPHABET[b - 1]


# --- Powers of the base ---

@pytest.mark.parametrize("b", [2, 3, 8, 10, 16, 36])
def test_powers_of_base_are_one_followed_by_zeros(b):
    for k in range(0, 8):
        assert to_base(b**k, b) == "1" + "0" * k


@pytest.mark.parametrize("b", [2, 3, 8, 10, 16, 36])
def test_one_less_than_power_is_all_max_digits(b):
    for k in range(1, 8):
        assert to_base(b**k - 1, b) == ALPHABET[b - 1] * k


# --- Base 2 specifics ---

@pytest.mark.parametrize(
    "num, expected",
    [
        (0b1, "1"),
        (0b10, "10"),
        (0b1011, "1011"),
        (0b11111111, "11111111"),
        (0b1000000000, "1000000000"),
    ],
)
def test_base2_binary_literals(num, expected):
    assert to_base(num, 2) == expected


# --- Large values ---

def test_large_value_base2():
    n = 10**18
    result = to_base(n, 2)
    assert result == bin(n)[2:]


def test_large_value_base16():
    n = 10**18
    assert to_base(n, 16) == format(n, "X")


def test_large_value_base36_roundtrip():
    n = 10**30 + 12345
    result = to_base(n, 36)
    assert int(result, 36) == n


# --- Output format properties ---

@pytest.mark.parametrize("b", range(2, 37))
def test_output_uses_only_valid_digits(b):
    allowed = set(ALPHABET[:b])
    for n in range(1, 300):
        result = to_base(n, b)
        assert set(result) <= allowed


@pytest.mark.parametrize("b", range(2, 37))
def test_output_has_no_leading_zero(b):
    for n in range(1, 300):
        assert to_base(n, b)[0] != "0"


def test_output_is_uppercase_for_hex():
    result = to_base(0xABCDEF, 16)
    assert result == "ABCDEF"
    assert result == result.upper()
    assert not any(c in string.ascii_lowercase for c in result)


def test_output_is_str_type():
    assert isinstance(to_base(42, 7), str)


# --- Round-trip against stdlib int() as an independent oracle ---

@pytest.mark.parametrize("b", range(2, 37))
def test_roundtrip_small_range(b):
    for n in range(1, 500):
        assert int(to_base(n, b), b) == n


@pytest.mark.parametrize("b", [2, 7, 10, 16, 36])
def test_roundtrip_boundary_values(b):
    for n in [b - 1, b, b + 1, b * b - 1, b * b, b**3 - 1, b**3]:
        assert int(to_base(n, b), b) == n


@pytest.mark.parametrize("b", [2, 10, 16, 36])
def test_roundtrip_spread_values(b):
    # Deterministic spread of values across several magnitudes; no randomness.
    value = 1
    for _ in range(60):
        value = (value * 1103515245 + 12345) % (2**64)
        n = value + 1
        assert int(to_base(n, b), b) == n


# --- Length properties ---

@pytest.mark.parametrize("b", [2, 10, 16, 36])
def test_length_matches_digit_count_formula(b):
    for n in range(1, 2000):
        digits = 0
        m = n
        while m > 0:
            m //= b
            digits += 1
        assert len(to_base(n, b)) == digits


@pytest.mark.parametrize("b", [2, 5, 10, 16, 36])
def test_length_grows_exactly_at_powers_of_base(b):
    for k in range(1, 6):
        assert len(to_base(b**k - 1, b)) == k
        assert len(to_base(b**k, b)) == k + 1


# --- Ordering / digit position correctness ---

def test_most_significant_digit_first():
    # 1*100 + 2*10 + 3 = 123 in base 10 -> digits must read in order.
    assert to_base(123, 10) == "123"


def test_digit_positions_not_reversed():
    # 2*16 + 1 = 33 -> "21", not "12".
    assert to_base(33, 16) == "21"


def test_digit_positions_base8():
    # 1*64 + 2*8 + 3 = 83 -> "123"
    assert to_base(83, 8) == "123"


def test_monotonic_in_length_for_base10():
    prev_len = 0
    for n in range(1, 1200):
        length = len(to_base(n, 10))
        assert length >= prev_len
        prev_len = length


def test_consecutive_values_base2_are_binary_counting():
    expected = [bin(n)[2:] for n in range(1, 257)]
    actual = [to_base(n, 2) for n in range(1, 257)]
    assert actual == expected


def test_consecutive_values_base16_match_format():
    for n in range(1, 1024):
        assert to_base(n, 16) == format(n, "X")


# --- Consistency across bases ---

def test_same_value_different_bases_agree_via_int():
    n = 987654321
    for b in range(2, 37):
        assert int(to_base(n, b), b) == n


def test_base10_matches_str():
    for n in [1, 9, 10, 99, 100, 1234567, 10**12]:
        assert to_base(n, 10) == str(n)


def test_base16_matches_hex_format_without_prefix():
    for n in [1, 15, 16, 255, 256, 65535, 2**40]:
        assert to_base(n, 16) == format(n, "X")
