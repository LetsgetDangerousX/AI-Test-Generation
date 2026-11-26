import pytest

from next_palindrome import next_palindrome


def _is_palindrome(digits):
    return digits == digits[::-1]


def _palindromes_of_length(length):
    """Yield every palindrome with exactly `length` digits as a list of ints.

    Length 1 yields 0 through 9. For longer lengths the leading digit is nonzero.
    """
    half_len = (length + 1) // 2
    start = 0 if length == 1 else 10 ** (half_len - 1)
    for half in range(start, 10 ** half_len):
        s = str(half)
        if length % 2:
            full = s + s[:-1][::-1]
        else:
            full = s + s[::-1]
        yield [int(c) for c in full]


def _brute_next(digits):
    """Reference implementation: search upward for the next palindrome."""
    n = int("".join(map(str, digits)))
    m = n + 1
    while str(m) != str(m)[::-1]:
        m += 1
    return [int(c) for c in str(m)]


KNOWN_CASES = [
    # single digits
    ([0], [1]),
    ([1], [2]),
    ([8], [9]),
    ([9], [1, 1]),
    # two digits
    ([0, 0], [1, 1]),
    ([1, 1], [2, 2]),
    ([4, 4], [5, 5]),
    ([9, 9], [1, 0, 1]),
    # three digits
    ([1, 0, 1], [1, 1, 1]),
    ([1, 2, 1], [1, 3, 1]),
    ([1, 9, 1], [2, 0, 2]),
    ([9, 0, 9], [9, 1, 9]),
    ([8, 9, 8], [9, 0, 9]),
    ([9, 9, 9], [1, 0, 0, 1]),
    # four digits
    ([1, 0, 0, 1], [1, 1, 1, 1]),
    ([1, 9, 9, 1], [2, 0, 0, 2]),
    ([2, 0, 0, 2], [2, 1, 1, 2]),
    ([5, 9, 9, 5], [6, 0, 0, 6]),
    ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
    # five digits
    ([1, 4, 9, 4, 1], [1, 5, 0, 5, 1]),  # spec example
    ([1, 0, 0, 0, 1], [1, 0, 1, 0, 1]),
    ([1, 0, 9, 0, 1], [1, 1, 0, 1, 1]),
    ([3, 1, 4, 1, 3], [3, 1, 5, 1, 3]),
    ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
    # six digits
    ([1, 0, 0, 0, 0, 1], [1, 0, 1, 1, 0, 1]),
    ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
    ([1, 9, 9, 9, 9, 1], [2, 0, 0, 0, 0, 2]),
]


@pytest.mark.parametrize("digits, expected", KNOWN_CASES)
def test_known_values(digits, expected):
    assert next_palindrome(list(digits)) == expected


@pytest.mark.parametrize("length", range(1, 21))
def test_all_nines_grows_by_one_digit(length):
    digits = [9] * length
    expected = [1] + [0] * (length - 1) + [1]
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize("length", range(1, 21))
def test_all_nines_result_length(length):
    result = next_palindrome([9] * length)
    assert len(result) == length + 1


@pytest.mark.parametrize("digits", [[1, 0, 1], [1, 4, 9, 4, 1], [7, 7]])
def test_no_growth_without_all_nines(digits):
    assert len(next_palindrome(list(digits))) == len(digits)


def test_returns_list():
    result = next_palindrome([1, 2, 1])
    assert isinstance(result, list)


def test_returns_only_single_digits():
    result = next_palindrome([1, 9, 9, 9, 9, 1])
    assert all(isinstance(d, int) and 0 <= d <= 9 for d in result)


def test_spec_example_exact():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


def test_middle_digit_increments_once_for_odd_length():
    # Odd length: the middle digit is both high and low; it must change by exactly one.
    assert next_palindrome([1, 2, 1]) == [1, 3, 1]
    assert next_palindrome([4, 5, 4]) == [4, 6, 4]


def test_even_length_increments_both_halves():
    assert next_palindrome([1, 1]) == [2, 2]
    assert next_palindrome([3, 2, 2, 3]) == [3, 3, 3, 3]


@pytest.mark.parametrize("length", range(1, 7))
def test_exhaustive_against_brute_force(length):
    count = 0
    for digits in _palindromes_of_length(length):
        count += 1
        expected = _brute_next(digits)
        actual = next_palindrome(list(digits))
        assert actual == expected, f"input={digits}"
        assert _is_palindrome(actual), f"input={digits}"
    assert count > 0


def test_large_palindrome_with_middle_carry():
    # 1 followed by 498 zeros followed by 1 (500 digits total)
    digits = [1] + [0] * 498 + [1]
    expected = [1] + [0] * 248 + [1, 1] + [0] * 248 + [1]
    assert next_palindrome(list(digits)) == expected


def test_large_all_nines():
    digits = [9] * 1000
    assert next_palindrome(digits) == [1] + [0] * 999 + [1]


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        next_palindrome(None)


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        next_palindrome(12321)
