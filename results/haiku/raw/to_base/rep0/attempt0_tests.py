import random
import string

import pytest

from to_base import to_base


ALPHABET = string.digits + string.ascii_uppercase


# --- Spec example -----------------------------------------------------------

def test_spec_example_31_hex():
    assert to_base(31, 16) == "1F"


# --- Single-digit results ---------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_one_is_always_one(b):
    assert to_base(1, b) == "1"


@pytest.mark.parametrize("b", range(2, 37))
def test_largest_single_digit(b):
    # b-1 is the largest digit in base b and must map to a single symbol.
    assert to_base(b - 1, b) == ALPHABET[b - 1]


@pytest.mark.parametrize("b", range(2, 37))
def test_base_itself_is_ten(b):
    assert to_base(b, b) == "10"


@pytest.mark.parametrize(
    "num, b, expected",
    [
        (2, 2, "10"),
        (3, 2, "11"),
        (5, 2, "101"),
        (7, 8, "7"),
        (8, 8, "10"),
        (9, 8, "11"),
        (15, 16, "F"),
        (16, 16, "10"),
        (10, 11, "A"),
        (11, 11, "10"),
        (25, 26, "P"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (37, 36, "11"),
    ],
)
def test_small_known_values(num, b, expected):
    assert to_base(num, b) == expected


# --- Known multi-digit values -----------------------------------------------

@pytest.mark.parametrize(
    "num, b, expected",
    [
        (255, 2, "11111111"),
        (256, 2, "100000000"),
        (255, 16, "FF"),
        (256, 16, "100"),
        (123, 10, "123"),
        (100, 8, "144"),
        (9, 3, "100"),
        (255, 36, "73"),
        (1295, 36, "ZZ"),
        (1296, 36, "100"),
        (1000, 10, "1000"),
        (1000, 2, "1111101000"),
        (0xABCDEF, 16, "ABCDEF"),
    ],
)
def test_multi_digit_known_values(num, b, expected):
    assert to_base(num, b) == expected


# --- Powers of the base -----------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
@pytest.mark.parametrize("k", range(0, 6))
def test_power_of_base_is_one_followed_by_zeros(b, k):
    assert to_base(b ** k, b) == "1" + "0" * k


# --- All-max-digit values (b^k - 1) -----------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
@pytest.mark.parametrize("k", range(1, 6))
def test_b_pow_k_minus_one_is_all_max_digits(b, k):
    assert to_base(b ** k - 1, b) == ALPHABET[b - 1] * k


# --- Binary and hex cross-checks against format() ---------------------------

@pytest.mark.parametrize("num", [1, 2, 3, 7, 8, 100, 1023, 1024, 65535, 2**31 - 1])
def test_binary_matches_bin_builtin(num):
    assert to_base(num, 2) == format(num, "b")


@pytest.mark.parametrize("num", [1, 9, 10, 15, 16, 255, 4096, 65535, 2**32 + 1])
def test_hex_matches_hex_builtin(num):
    assert to_base(num, 16) == format(num, "X")


@pytest.mark.parametrize("num", [1, 8, 9, 63, 64, 511, 4096, 99999])
def test_octal_matches_oct_builtin(num):
    assert to_base(num, 8) == format(num, "o")


@pytest.mark.parametrize("num", [1, 9, 10, 99, 100, 12345, 10**9])
def test_base_ten_is_identity(num):
    assert to_base(num, 10) == str(num)


# --- Output format properties -----------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_output_is_str_type(b):
    assert isinstance(to_base(12345, b), str)


@pytest.mark.parametrize("b", range(2, 37))
def test_output_uses_only_uppercase_alphabet(b):
    result = to_base(987654321, b)
    valid = set(ALPHABET[:b])
    assert result and set(result) <= valid


@pytest.mark.parametrize("b", range(2, 37))
def test_no_leading_zero(b):
    for num in (1, b - 1, b, b + 1, b * b, 10**6):
        assert to_base(num, b)[0] != "0"


def test_no_lowercase_letters_in_hex():
    assert to_base(0xDEADBEEF, 16) == "DEADBEEF"
    assert to_base(0xDEADBEEF, 16).islower() is False


# --- Round-trip property (seeded for determinism) ---------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_round_trip_with_int_parser(b):
    rng = random.Random(20240601 + b)
    for _ in range(100):
        num = rng.randint(1, 10**12)
        encoded = to_base(num, b)
        assert int(encoded, b) == num


@pytest.mark.parametrize("b", [2, 7, 16, 36])
def test_round_trip_small_range_exhaustive(b):
    for num in range(1, 300):
        assert int(to_base(num, b), b) == num


# --- Length properties ------------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_digit_count_matches_boundaries(b):
    # For num in [b^(k-1), b^k - 1] the result has exactly k digits.
    for k in range(1, 5):
        low = b ** (k - 1)
        high = b ** k - 1
        assert len(to_base(low, b)) == k
        assert len(to_base(high, b)) == k
        assert len(to_base(high + 1, b)) == k + 1


# --- Large values -----------------------------------------------------------

def test_large_power_of_two_in_binary():
    assert to_base(2 ** 1000, 2) == "1" + "0" * 1000


def test_large_number_round_trip_base_36():
    num = 36 ** 200 + 12345
    result = to_base(num, 36)
    assert int(result, 36) == num
    assert len(result) == 201


def test_large_number_hex_matches_builtin():
    num = 16 ** 150 - 7
    assert to_base(num, 16) == format(num, "X")


# --- Boundary between bases -------------------------------------------------

def test_base_two_vs_base_three_distinct_for_same_number():
    assert to_base(10, 2) == "1010"
    assert to_base(10, 3) == "101"


def test_base_36_uses_letter_z_as_top_digit():
    assert to_base(35, 36) == "Z"
    assert to_base(70, 36) == "1Y"
    assert to_base(71, 36) == "1Z"
