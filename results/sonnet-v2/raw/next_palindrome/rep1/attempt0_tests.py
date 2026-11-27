import pytest

from next_palindrome import next_palindrome


def to_digits(number):
    return [int(char) for char in str(number)]


def palindromes_below(limit):
    return [n for n in range(limit) if str(n) == str(n)[::-1]]


def test_docstring_example():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


@pytest.mark.parametrize("digit", range(9))
def test_single_digit_below_nine_increments(digit):
    assert next_palindrome([digit]) == [digit + 1]


def test_single_nine_becomes_eleven():
    assert next_palindrome([9]) == [1, 1]


@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 1], [2, 2]),
        ([5, 5], [6, 6]),
        ([8, 8], [9, 9]),
        ([1, 2, 1], [1, 3, 1]),
        ([1, 0, 1], [1, 1, 1]),
        ([8, 8, 8], [8, 9, 8]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([2, 0, 0, 2], [2, 1, 1, 2]),
        ([1, 2, 3, 2, 1], [1, 2, 4, 2, 1]),
        ([4, 5, 6, 6, 5, 4], [4, 5, 7, 7, 5, 4]),
        ([1, 2, 3, 4, 3, 2, 1], [1, 2, 3, 5, 3, 2, 1]),
    ],
)
def test_increment_middle_without_carry(digits, expected):
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 9, 1], [2, 0, 2]),
        ([8, 9, 8], [9, 0, 9]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([8, 9, 9, 8], [9, 0, 0, 9]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([2, 3, 9, 3, 2], [2, 4, 0, 4, 2]),
        ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
        ([3, 9, 9, 9, 9, 3], [4, 0, 0, 0, 0, 4]),
        ([9, 0, 9], [9, 1, 9]),
        ([9, 8, 9], [9, 9, 9]),
        ([9, 4, 4, 9], [9, 5, 5, 9]),
        ([7, 9, 4, 9, 7], [7, 9, 5, 9, 7]),
    ],
)
def test_carry_and_nines_handling(digits, expected):
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 7, 20, 21])
def test_all_nines_grows_by_one_digit(length):
    expected = [1] + [0] * (length - 1) + [1]
    assert next_palindrome([9] * length) == expected


def test_very_long_even_length_carry():
    digits = [1] + [9] * 100 + [1]
    expected = [2] + [0] * 100 + [2]
    assert next_palindrome(digits) == expected


def test_very_long_odd_length_without_carry():
    digits = [7] * 101
    expected = [7] * 50 + [8] + [7] * 50
    assert next_palindrome(digits) == expected


def test_repeated_calls_produce_successive_palindromes():
    current = [8, 8]
    results = []
    for _ in range(4):
        current = next_palindrome(list(current))
        results.append(list(current))
    assert results == [[9, 9], [1, 0, 1], [1, 1, 1], [1, 2, 1]]


def test_matches_brute_force_for_all_small_palindromes():
    palindromes = palindromes_below(200000)
    for current, following in zip(palindromes, palindromes[1:]):
        assert next_palindrome(to_digits(current)) == to_digits(following), current
