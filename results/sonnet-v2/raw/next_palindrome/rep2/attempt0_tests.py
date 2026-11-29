import pytest

from next_palindrome import next_palindrome


def digits(number):
    return [int(char) for char in str(number)]


@pytest.mark.parametrize(
    "current, expected",
    [
        ([0], [1]),
        ([1], [2]),
        ([5], [6]),
        ([8], [9]),
    ],
)
def test_single_digit_increments(current, expected):
    assert next_palindrome(current) == expected


def test_single_nine_rolls_over_to_eleven():
    assert next_palindrome([9]) == [1, 1]


@pytest.mark.parametrize(
    "current, expected",
    [
        ([1, 1], [2, 2]),
        ([5, 5], [6, 6]),
        ([8, 8], [9, 9]),
    ],
)
def test_two_digits_increment_both(current, expected):
    assert next_palindrome(current) == expected


@pytest.mark.parametrize(
    "current, expected",
    [
        ([1, 0, 1], [1, 1, 1]),
        ([1, 2, 1], [1, 3, 1]),
        ([5, 8, 5], [5, 9, 5]),
        ([9, 8, 9], [9, 9, 9]),
    ],
)
def test_odd_length_increments_only_middle_once(current, expected):
    assert next_palindrome(current) == expected


@pytest.mark.parametrize(
    "current, expected",
    [
        ([1, 0, 0, 1], [1, 1, 1, 1]),
        ([2, 3, 3, 2], [2, 4, 4, 2]),
        ([4, 8, 8, 4], [4, 9, 9, 4]),
        ([1, 2, 3, 3, 2, 1], [1, 2, 4, 4, 2, 1]),
    ],
)
def test_even_length_increments_middle_pair(current, expected):
    assert next_palindrome(current) == expected


@pytest.mark.parametrize(
    "current, expected",
    [
        ([1, 9, 1], [2, 0, 2]),
        ([8, 9, 8], [9, 0, 9]),
        ([1, 4, 9, 4, 1], [1, 5, 0, 5, 1]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([3, 9, 9, 9, 3], [4, 0, 0, 0, 4]),
        ([1, 2, 9, 2, 1], [1, 3, 0, 3, 1]),
    ],
)
def test_odd_length_carry(current, expected):
    assert next_palindrome(current) == expected


@pytest.mark.parametrize(
    "current, expected",
    [
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([8, 9, 9, 8], [9, 0, 0, 9]),
        ([1, 4, 9, 9, 4, 1], [1, 5, 0, 0, 5, 1]),
        ([2, 9, 9, 9, 9, 2], [3, 0, 0, 0, 0, 3]),
    ],
)
def test_even_length_carry(current, expected):
    assert next_palindrome(current) == expected


@pytest.mark.parametrize(
    "current, expected",
    [
        ([9, 0, 9], [9, 1, 9]),
        ([9, 4, 4, 9], [9, 5, 5, 9]),
        ([9, 9, 0, 9, 9], [9, 9, 1, 9, 9]),
    ],
)
def test_outer_nines_stay_when_middle_not_nine(current, expected):
    assert next_palindrome(current) == expected


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 6, 9, 10])
def test_all_nines_grows_by_one_digit(length):
    expected = [1] + [0] * (length - 1) + [1]
    assert next_palindrome([9] * length) == expected


def test_long_all_nines():
    assert next_palindrome([9] * 1001) == [1] + [0] * 1000 + [1]


def test_long_input_without_carry():
    current = [1] * 1001
    expected = [1] * 500 + [2] + [1] * 500
    assert next_palindrome(current) == expected


def test_long_input_with_deep_carry():
    current = [1] + [9] * 1000 + [1]
    expected = [2] + [0] * 1000 + [2]
    assert next_palindrome(current) == expected


def test_successive_calls_produce_successive_palindromes():
    value = [0]
    produced = []
    for _ in range(21):
        value = next_palindrome(list(value))
        produced.append(list(value))
    expected = [digits(n) for n in range(1, 10)]
    expected += [digits(n) for n in range(11, 100, 11)]
    expected += [digits(101), digits(111), digits(121)]
    assert produced == expected


def test_matches_brute_force_for_all_small_palindromes():
    palindromes = [n for n in range(100002) if str(n) == str(n)[::-1]]
    for current, following in zip(palindromes, palindromes[1:]):
        assert next_palindrome(digits(current)) == digits(following), current
