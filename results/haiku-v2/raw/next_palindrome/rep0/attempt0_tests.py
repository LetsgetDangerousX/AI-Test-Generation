import itertools
import random

import pytest

from next_palindrome import next_palindrome


def _to_int(digits):
    return int("".join(str(d) for d in digits))


def _to_digits(n):
    return [int(c) for c in str(n)]


def _brute_next_palindrome(digits):
    """Reference: smallest palindrome strictly greater than the input, by linear search."""
    x = _to_int(digits) + 1
    while True:
        s = str(x)
        if s == s[::-1]:
            return _to_digits(x)
        x += 1


def _make_palindrome(half, length):
    """Build a palindrome of `length` digits from its leading ceil(length/2) digits."""
    left = list(half)
    right = left[: length // 2][::-1]
    return left + right


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


# ---------------------------------------------------------------------------
# Single-digit boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([0], [1]),
        ([1], [2]),
        ([7], [8]),
        ([8], [9]),
        ([9], [1, 1]),
    ],
    ids=["zero", "one", "seven", "eight", "nine_overflows"],
)
def test_single_digit(digits, expected):
    assert next_palindrome(list(digits)) == expected


# ---------------------------------------------------------------------------
# Two-digit palindromes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 1], [2, 2]),
        ([2, 2], [3, 3]),
        ([8, 8], [9, 9]),
        ([9, 9], [1, 0, 0, 1]),
    ],
    ids=["11", "22", "88", "99"],
)
def test_two_digit(digits, expected):
    assert next_palindrome(list(digits)) == expected


# ---------------------------------------------------------------------------
# Odd-length, no carry beyond the middle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 0, 1], [1, 1, 1]),
        ([1, 2, 1], [1, 3, 1]),
        ([1, 0, 0, 0, 1], [1, 0, 1, 0, 1]),
        ([1, 0, 9, 0, 1], [1, 1, 0, 1, 1]),
        ([9, 9, 0, 9, 9], [9, 9, 1, 9, 9]),
        ([9, 9, 8, 9, 9], [9, 9, 9, 9, 9]),
        ([9, 8, 9], [9, 9, 9]),
        ([9, 1, 9], [9, 2, 9]),
    ],
)
def test_odd_length_no_overflow(digits, expected):
    assert next_palindrome(list(digits)) == expected


# ---------------------------------------------------------------------------
# Even-length, no carry beyond the middle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 0, 0, 1], [1, 1, 1, 1]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([2, 3, 3, 2], [2, 3, 4, 3, 2][:0] + [2, 4, 4, 2]),
    ],
)
def test_even_length_no_overflow(digits, expected):
    assert next_palindrome(list(digits)) == expected


# ---------------------------------------------------------------------------
# Carry propagating through the middle and into the outer digits
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 9, 1], [2, 0, 2]),
        ([2, 9, 2], [3, 0, 3]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
    ],
)
def test_carry_through_middle(digits, expected):
    assert next_palindrome(list(digits)) == expected


# ---------------------------------------------------------------------------
# All-nines inputs: result grows by one digit
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([9, 9, 9], [1, 0, 0, 0, 1]),
        ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
        ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
    ],
)
def test_all_nines(digits, expected):
    assert next_palindrome(list(digits)) == expected


@pytest.mark.parametrize("length", list(range(1, 11)))
def test_all_nines_length_grows_by_one(length):
    result = next_palindrome([9] * length)
    assert len(result) == length + 1
    assert result == [1] + [0] * (length - 1) + [1]


# ---------------------------------------------------------------------------
# Output properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "digits",
    [[1, 4, 9, 4, 1], [9, 9, 9], [1, 9, 9, 1], [2, 9, 2], [7, 8, 7]],
)
def test_output_is_palindrome_and_strictly_greater(digits):
    result = next_palindrome(list(digits))
    assert result == result[::-1]
    assert _to_int(result) > _to_int(digits)
    assert all(isinstance(d, int) and 0 <= d <= 9 for d in result)


# ---------------------------------------------------------------------------
# Exhaustive comparison against brute force for all palindromes up to 4 digits
# ---------------------------------------------------------------------------

def _exhaustive_palindromes(max_length):
    cases = []
    for length in range(1, max_length + 1):
        half_len = (length + 1) // 2
        for half in itertools.product(range(10), repeat=half_len):
            if half[0] == 0 and length > 1:
                continue
            cases.append(_make_palindrome(half, length))
    return cases


EXHAUSTIVE_CASES = _exhaustive_palindromes(4)


@pytest.mark.parametrize("digits", EXHAUSTIVE_CASES, ids=lambda d: "".join(map(str, d)))
def test_exhaustive_up_to_four_digits(digits):
    assert next_palindrome(list(digits)) == _brute_next_palindrome(digits)


# ---------------------------------------------------------------------------
# Seeded random palindromes of larger lengths against brute force
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", [5, 6, 7])
def test_seeded_random_palindromes(length):
    rng = random.Random(20240601 + length)
    half_len = (length + 1) // 2
    for _ in range(40):
        half = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(half_len - 1)]
        digits = _make_palindrome(half, length)
        assert next_palindrome(list(digits)) == _brute_next_palindrome(digits), digits
