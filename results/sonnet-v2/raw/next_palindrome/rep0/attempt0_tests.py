import pytest

from next_palindrome import next_palindrome


def to_digits(number):
    return [int(char) for char in str(number)]


PALINDROMES = [n for n in range(0, 100002) if str(n) == str(n)[::-1]]
CONSECUTIVE_PAIRS = list(zip(PALINDROMES, PALINDROMES[1:]))


def test_docstring_example():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


@pytest.mark.parametrize("digit", range(0, 9))
def test_single_digit_below_nine_is_incremented(digit):
    assert next_palindrome([digit]) == [digit + 1]


def test_single_nine_becomes_eleven():
    assert next_palindrome([9]) == [1, 1]


@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 1], [2, 2]),
        ([8, 8], [9, 9]),
        ([1, 0, 1], [1, 1, 1]),
        ([1, 8, 1], [1, 9, 1]),
        ([9, 8, 9], [9, 9, 9]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([1, 0, 0, 1], [1, 1, 1, 1]),
        ([1, 2, 3, 2, 1], [1, 2, 4, 2, 1]),
        ([4, 5, 6, 6, 5, 4], [4, 5, 7, 7, 5, 4]),
        ([1, 2, 3, 4, 3, 2, 1], [1, 2, 3, 5, 3, 2, 1]),
    ],
)
def test_middle_increment_without_carry(digits, expected):
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 9, 1], [2, 0, 2]),
        ([8, 9, 8], [9, 0, 9]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([8, 9, 9, 8], [9, 0, 0, 9]),
        ([1, 2, 9, 2, 1], [1, 3, 0, 3, 1]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
        ([2, 9, 9, 9, 9, 2], [3, 0, 0, 0, 0, 3]),
        ([7, 3, 9, 9, 9, 3, 7], [7, 4, 0, 0, 0, 4, 7]),
    ],
)
def test_carry_propagates_outward(digits, expected):
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize(
    "digits, expected",
    [
        ([9, 1, 9], [9, 2, 9]),
        ([9, 0, 0, 9], [9, 1, 1, 9]),
        ([9, 9, 1, 9, 9], [9, 9, 2, 9, 9]),
        ([1, 9, 2, 9, 1], [1, 9, 3, 9, 1]),
    ],
)
def test_outer_nines_untouched_when_middle_is_not_nine(digits, expected):
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 7, 20, 21])
def test_all_nines_grows_by_one_digit(length):
    expected = [1] + [0] * (length - 1) + [1]
    assert next_palindrome([9] * length) == expected


@pytest.mark.parametrize("length", [1000, 1001])
def test_long_input_with_full_carry_except_ends(length):
    digits = [1] + [9] * (length - 2) + [1]
    expected = [2] + [0] * (length - 2) + [2]
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize(
    "low, high",
    [(0, 100), (100, 1000), (1000, 10000), (10000, 100001)],
)
def test_matches_every_consecutive_palindrome(low, high):
    pairs = [(a, b) for a, b in CONSECUTIVE_PAIRS if low <= a < high]
    assert pairs
    for current, following in pairs:
        assert next_palindrome(to_digits(current)) == to_digits(following), current


def test_repeated_calls_walk_the_sequence():
    digits = [8]
    results = []
    for _ in range(4):
        digits = next_palindrome(list(digits))
        results.append(list(digits))
    assert results == [[9], [1, 1], [2, 2], [3, 3]]
