import random
import string

import pytest

from to_base import to_base

DIGITS = string.digits + string.ascii_uppercase  # '0'..'9' then 'A'..'Z'


def reference_to_base(num, b):
    """Independent reference: build digits least-significant first, then reverse."""
    digits = []
    while num > 0:
        num, rem = divmod(num, b)
        digits.append(DIGITS[rem])
    return "".join(reversed(digits))


# ---------------------------------------------------------------------------
# Spec example and hand-checked values
# ---------------------------------------------------------------------------

def test_spec_example_31_hex():
    assert to_base(31, 16) == "1F"


@pytest.mark.parametrize(
    "num,b,expected",
    [
        (1, 2, "1"),
        (2, 2, "10"),
        (5, 2, "101"),
        (255, 2, "11111111"),
        (7, 8, "7"),
        (8, 8, "10"),
        (3, 3, "10"),
        (26, 3, "222"),
        (9, 10, "9"),
        (10, 10, "10"),
        (12345, 10, "12345"),
        (100, 10, "100"),
        (15, 16, "F"),
        (10, 16, "A"),
        (255, 16, "FF"),
        (256, 16, "100"),
        (35, 36, "Z"),
        (36, 36, "10"),
        (1295, 36, "ZZ"),
    ],
)
def test_known_values(num, b, expected):
    assert to_base(num, b) == expected


# ---------------------------------------------------------------------------
# Digit alphabet boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_largest_single_digit_in_each_base(b):
    # b-1 is the largest single digit in base b.
    assert to_base(b - 1, b) == DIGITS[b - 1]


@pytest.mark.parametrize("b", range(2, 37))
def test_base_itself_is_one_zero(b):
    assert to_base(b, b) == "10"


@pytest.mark.parametrize("b", range(2, 37))
def test_b_squared_minus_one_is_all_max_digits(b):
    assert to_base(b * b - 1, b) == DIGITS[b - 1] * 2


@pytest.mark.parametrize(
    "num,expected",
    [(10, "A"), (11, "B"), (12, "C"), (13, "D"), (14, "E"), (15, "F")],
)
def test_letter_digits_are_uppercase(num, expected):
    assert to_base(num, 16) == expected


def test_no_lowercase_letters_in_base36_output():
    for n in range(1, 2000):
        s = to_base(n, 36)
        assert s == s.upper()
        assert s.isalnum()


# ---------------------------------------------------------------------------
# Powers of the base
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
@pytest.mark.parametrize("k", range(0, 6))
def test_powers_of_base(b, k):
    assert to_base(b ** k, b) == "1" + "0" * k


@pytest.mark.parametrize("b", [2, 8, 10, 16, 36])
def test_power_minus_one_gives_all_max_digits(b):
    for k in range(1, 6):
        assert to_base(b ** k - 1, b) == DIGITS[b - 1] * k


# ---------------------------------------------------------------------------
# Structural properties of the output
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("b", range(2, 37))
def test_no_leading_zero_for_positive_inputs(b):
    for n in list(range(1, 200)) + [b ** 3, b ** 3 + 1]:
        assert to_base(n, b)[0] != "0"


def test_output_is_str():
    assert isinstance(to_base(42, 7), str)


def test_output_uses_only_valid_digits_for_base():
    for b in range(2, 37):
        allowed = set(DIGITS[:b])
        for n in (1, b, b + 1, 12345, 987654321):
            s = to_base(n, b)
            assert set(s) <= allowed


def test_digit_order_is_most_significant_first():
    # 1*16^2 + 2*16 + 3 = 291 -> "123" in base 16, not "321".
    assert to_base(291, 16) == "123"
    # 2*36 + 1 = 73 -> "21" in base 36.
    assert to_base(73, 36) == "21"


# ---------------------------------------------------------------------------
# Large values
# ---------------------------------------------------------------------------

def test_large_power_of_two_in_binary():
    assert to_base(2 ** 100, 2) == "1" + "0" * 100


def test_large_power_of_ten_in_decimal():
    assert to_base(10 ** 30, 10) == "1" + "0" * 30


def test_large_value_base36_roundtrip():
    n = 36 ** 40 + 12345
    s = to_base(n, 36)
    assert int(s, 36) == n


# ---------------------------------------------------------------------------
# Round-trip and reference comparison (fixed seed, deterministic)
# ---------------------------------------------------------------------------

def test_roundtrip_with_python_int_parser():
    rng = random.Random(20240601)
    for _ in range(300):
        b = rng.randint(2, 36)
        n = rng.randint(1, 10 ** 18)
        assert int(to_base(n, b), b) == n


def test_matches_reference_implementation():
    rng = random.Random(777)
    for _ in range(300):
        b = rng.randint(2, 36)
        n = rng.randint(1, 10 ** 12)
        assert to_base(n, b) == reference_to_base(n, b)


@pytest.mark.parametrize("b", range(2, 37))
def test_consecutive_values_roundtrip(b):
    for n in range(1, 150):
        assert int(to_base(n, b), b) == n


def test_consecutive_values_are_strictly_increasing_in_base_order():
    # Using int() to decode: each successive output must decode to the successor.
    for b in (2, 10, 16, 36):
        prev = None
        for n in range(1, 300):
            s = to_base(n, b)
            if prev is not None:
                assert int(s, b) == int(prev, b) + 1
            prev = s


# ---------------------------------------------------------------------------
# Edge cases of the domain
# ---------------------------------------------------------------------------

def test_smallest_valid_input_one_in_every_base():
    for b in range(2, 37):
        assert to_base(1, b) == "1"


def test_base_two_matches_bin_builtin_for_range():
    for n in range(1, 500):
        assert to_base(n, 2) == bin(n)[2:]


def test_base_sixteen_matches_hex_builtin_for_range_uppercased():
    for n in range(1, 500):
        assert to_base(n, 16) == format(n, "X")


def test_base_eight_matches_oct_builtin_for_range():
    for n in range(1, 500):
        assert to_base(n, 8) == oct(n)[2:]


# Note: The specification's preconditions (num > 0, 2 <= b <= 36) define the
# domain. Behavior outside that domain is unspecified, so no tests assert on
# zero, negative numbers, or bases outside [2, 36].
