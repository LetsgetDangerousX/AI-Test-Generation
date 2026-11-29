import string

import pytest

from to_base import to_base


ALPHABET = string.digits + string.ascii_uppercase


# --- Spec example -----------------------------------------------------------

def test_spec_example_31_in_base_16():
    assert to_base(31, 16) == "1F"


# --- Single-digit results ---------------------------------------------------

@pytest.mark.parametrize("num, b, expected", [
    (1, 2, "1"),
    (1, 10, "1"),
    (1, 36, "1"),
    (2, 3, "2"),
    (9, 10, "9"),
    (10, 11, "A"),
    (15, 16, "F"),
    (35, 36, "Z"),
    (34, 35, "Y"),
])
def test_single_digit_results(num, b, expected):
    assert to_base(num, b) == expected


# --- Two-digit boundaries: num == b, b-1, b+1, b*b-1 -----------------------

@pytest.mark.parametrize("num, b, expected", [
    (2, 2, "10"),
    (3, 3, "10"),
    (10, 10, "10"),
    (16, 16, "10"),
    (36, 36, "10"),
    (11, 11, "10"),
    (19, 20, "J"),
    (20, 20, "10"),
    (30, 31, "U"),
    (35, 36, "Z"),
])
def test_base_boundary_values(num, b, expected):
    assert to_base(num, b) == expected


@pytest.mark.parametrize("num, b, expected", [
    (8, 3, "22"),
    (5, 2, "101"),
    (10, 16, "A"),
    (17, 16, "11"),
    (100, 10, "100"),
    (1000, 10, "1000"),
    (255, 10, "255"),
    (1295, 36, "ZZ"),
    (36, 2, "100100"),
])
def test_two_or_more_digit_values(num, b, expected):
    assert to_base(num, b) == expected


# --- Base 2 and common bases ------------------------------------------------

@pytest.mark.parametrize("num, expected", [
    (1, "1"),
    (2, "10"),
    (3, "11"),
    (4, "100"),
    (5, "101"),
    (6, "110"),
    (7, "111"),
    (8, "1000"),
    (255, "11111111"),
    (256, "100000000"),
])
def test_base_2(num, expected):
    assert to_base(num, 2) == expected


@pytest.mark.parametrize("num, expected", [
    (255, "FF"),
    (256, "100"),
    (4095, "FFF"),
    (4096, "1000"),
    (0xDEADBEEF, "DEADBEEF"),
])
def test_base_16(num, expected):
    assert to_base(num, 16) == expected


@pytest.mark.parametrize("num, expected", [
    (255, "377"),
    (511, "777"),
    (512, "1000"),
    (8, "10"),
])
def test_base_8(num, expected):
    assert to_base(num, 8) == expected


@pytest.mark.parametrize("num, expected", [
    (255, "73"),
    (1295, "ZZ"),
    (1296, "100"),
    (46655, "ZZZ"),
    (46656, "1000"),
])
def test_base_36(num, expected):
    assert to_base(num, 36) == expected


# --- Base 10 agrees with str() ----------------------------------------------

@pytest.mark.parametrize("num", [1, 9, 10, 99, 100, 999, 1000, 12345, 999999])
def test_base_10_matches_str(num):
    assert to_base(num, 10) == str(num)


def test_base_10_range_matches_str():
    for num in range(1, 300):
        assert to_base(num, 10) == str(num)


# --- Large values -----------------------------------------------------------

def test_large_power_of_ten_base_10():
    assert to_base(10**18, 10) == "1" + "0" * 18


def test_large_power_of_two_base_2():
    assert to_base(2**40, 2) == "1" + "0" * 40


def test_large_power_of_base_36():
    assert to_base(36**10, 36) == "1" + "0" * 10


def test_large_all_max_digits_base_36():
    num = 36**8 - 1
    assert to_base(num, 36) == "Z" * 8


def test_large_all_ones_base_2():
    num = 2**64 - 1
    assert to_base(num, 2) == "1" * 64


def test_large_value_base_7_round_trip():
    num = 7**30 + 12345
    assert to_base(num, 7) == format_reference(num, 7)


# --- Digit alphabet correctness --------------------------------------------

def test_digits_10_through_35_map_to_uppercase_letters():
    for value in range(10, 36):
        assert to_base(value, 36) == ALPHABET[value]


def test_all_single_digits_base_36():
    for value in range(1, 36):
        assert to_base(value, 36) == ALPHABET[value]


def test_output_uses_uppercase_not_lowercase():
    result = to_base(35 * 36 + 35, 36)
    assert result == "ZZ"
    assert result == result.upper()
    assert not any(ch.islower() for ch in result)


# --- Property-style checks over a deterministic range ----------------------

def format_reference(num, b):
    """Simple independent reference using divmod, for cross-checking."""
    if num == 0:
        return "0"
    digits = []
    while num:
        num, rem = divmod(num, b)
        digits.append(ALPHABET[rem])
    return "".join(reversed(digits))


@pytest.mark.parametrize("b", range(2, 37))
def test_round_trip_with_int_for_all_bases(b):
    for num in range(1, 200):
        result = to_base(num, b)
        assert int(result, b) == num


@pytest.mark.parametrize("b", range(2, 37))
def test_matches_reference_for_all_bases(b):
    for num in list(range(1, 150)) + [b**k for k in range(1, 6)] + [b**k - 1 for k in range(1, 6)]:
        assert to_base(num, b) == format_reference(num, b)


@pytest.mark.parametrize("b", range(2, 37))
def test_output_has_no_leading_zero(b):
    for num in range(1, 150):
        result = to_base(num, b)
        assert result[0] != "0"


@pytest.mark.parametrize("b", range(2, 37))
def test_all_characters_are_valid_digits_for_base(b):
    valid = set(ALPHABET[:b])
    for num in range(1, 150):
        result = to_base(num, b)
        assert set(result) <= valid


@pytest.mark.parametrize("b", range(2, 37))
def test_digit_count_is_minimal(b):
    # num in [b**(k-1), b**k - 1] must produce exactly k digits.
    for k in range(1, 5):
        low = b ** (k - 1)
        high = b ** k - 1
        assert len(to_base(low, b)) == k
        assert len(to_base(high, b)) == k
        assert len(to_base(high + 1, b)) == k + 1


@pytest.mark.parametrize("b", range(2, 37))
def test_power_of_base_is_one_followed_by_zeros(b):
    for k in range(0, 6):
        assert to_base(b**k, b) == "1" + "0" * k


@pytest.mark.parametrize("b", range(2, 37))
def test_max_k_digit_value_is_all_top_digit(b):
    top = ALPHABET[b - 1]
    for k in range(1, 6):
        assert to_base(b**k - 1, b) == top * k


# --- Return type ------------------------------------------------------------

@pytest.mark.parametrize("num, b", [(1, 2), (31, 16), (12345, 36), (10**12, 7)])
def test_returns_str(num, b):
    assert isinstance(to_base(num, b), str)


# --- Determinism -----------------------------------------------------------

def test_repeated_calls_are_consistent():
    first = [to_base(n, 36) for n in range(1, 100)]
    second = [to_base(n, 36) for n in range(1, 100)]
    assert first == second


def test_does_not_mutate_expected_results_between_calls():
    assert to_base(31, 16) == "1F"
    assert to_base(255, 16) == "FF"
    assert to_base(31, 16) == "1F"
