import pytest

from next_palindrome import next_palindrome


def digits(n):
    return [int(c) for c in str(n)]


def brute_next_palindrome(n):
    m = n + 1
    while str(m) != str(m)[::-1]:
        m += 1
    return m


def all_nines_expected(length):
    return [1] + [0] * (length - 1) + [1]


# --- Spec example -----------------------------------------------------------

def test_spec_example():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


# --- Single digit -----------------------------------------------------------

@pytest.mark.parametrize("d", range(0, 9))
def test_single_digit_increments(d):
    assert next_palindrome([d]) == [d + 1]


def test_single_nine_overflows_to_eleven():
    assert next_palindrome([9]) == [1, 1]


# --- Two digits -------------------------------------------------------------

@pytest.mark.parametrize(
    "src, expected",
    [
        ([1, 1], [2, 2]),
        ([4, 4], [5, 5]),
        ([8, 8], [9, 9]),
        ([9, 9], [1, 0, 1]),
    ],
)
def test_two_digit_cases(src, expected):
    assert next_palindrome(src) == expected


# --- Three digits (odd length, single center digit) -------------------------

@pytest.mark.parametrize(
    "src, expected",
    [
        ([1, 0, 1], [1, 1, 1]),
        ([1, 2, 1], [1, 3, 1]),
        ([1, 8, 1], [1, 9, 1]),
        ([1, 9, 1], [2, 0, 2]),
        ([2, 9, 2], [3, 0, 3]),
        ([9, 9, 9], [1, 0, 0, 1]),
    ],
)
def test_three_digit_cases(src, expected):
    assert next_palindrome(src) == expected


# --- Four digits (even length, no center digit) -----------------------------

@pytest.mark.parametrize(
    "src, expected",
    [
        ([1, 0, 0, 1], [1, 1, 1, 1]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([4, 9, 9, 4], [5, 0, 0, 5]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
    ],
)
def test_four_digit_cases(src, expected):
    assert next_palindrome(src) == expected


# --- Five digits (odd length, carries across the center) --------------------

@pytest.mark.parametrize(
    "src, expected",
    [
        ([1, 2, 3, 2, 1], [1, 2, 4, 2, 1]),
        ([1, 2, 9, 2, 1], [1, 3, 0, 3, 1]),
        ([1, 0, 9, 0, 1], [1, 1, 0, 1, 1]),
        ([1, 8, 9, 8, 1], [1, 9, 0, 9, 1]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([9, 1, 1, 1, 9], [9, 1, 2, 1, 9]),
        ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
    ],
)
def test_five_digit_cases(src, expected):
    assert next_palindrome(src) == expected


# --- Zero handling ----------------------------------------------------------

def test_zero_becomes_one():
    assert next_palindrome([0]) == [1]


# --- All-nines overflow: length grows by one, pattern 1 0...0 1 -------------

@pytest.mark.parametrize("length", range(1, 9))
def test_all_nines_overflow_pattern(length):
    src = [9] * length
    assert next_palindrome(src) == all_nines_expected(length)


@pytest.mark.parametrize("length", range(1, 9))
def test_all_nines_result_is_one_longer(length):
    result = next_palindrome([9] * length)
    assert len(result) == length + 1


def test_large_all_nines_overflow():
    length = 1000
    assert next_palindrome([9] * length) == all_nines_expected(length)


# --- Large non-overflow palindrome -----------------------------------------

def test_large_palindrome_increment_without_carry():
    # Length 1000: middle pair is indices 499 and 500.
    src = [1] + [0] * 998 + [1]
    expected = [1] + [0] * 498 + [1, 1] + [0] * 498 + [1]
    assert next_palindrome(src) == expected


# --- Output shape invariants ------------------------------------------------

@pytest.mark.parametrize(
    "src",
    [
        [5],
        [1, 1],
        [1, 2, 1],
        [1, 9, 9, 1],
        [1, 4, 9, 4, 1],
        [9, 9, 9],
    ],
)
def test_result_is_list_of_base_ten_digits(src):
    result = next_palindrome(list(src))
    assert isinstance(result, list)
    assert all(isinstance(x, int) for x in result)
    assert all(0 <= x <= 9 for x in result)
    assert result[0] != 0


@pytest.mark.parametrize(
    "src",
    [
        [1, 2, 1],
        [1, 9, 9, 1],
        [1, 4, 9, 4, 1],
        [1, 8, 9, 8, 1],
    ],
)
def test_result_length_preserved_without_overflow(src):
    assert len(next_palindrome(list(src))) == len(src)


# --- Exhaustive correctness against brute force -----------------------------

def test_matches_brute_force_for_all_palindromes_below_10000():
    palindromes = [n for n in range(0, 10000) if str(n) == str(n)[::-1]]
    assert palindromes[0] == 0
    for p in palindromes:
        expected = brute_next_palindrome(p)
        result = next_palindrome(digits(p))
        assert result == digits(expected), f"input {p}"


def test_result_is_palindrome_for_all_palindromes_below_10000():
    for p in range(0, 10000):
        if str(p) != str(p)[::-1]:
            continue
        result = next_palindrome(digits(p))
        assert result == result[::-1], f"input {p}"


def test_chained_application_matches_brute_force_sequence():
    current = 1
    current_digits = [1]
    for _ in range(300):
        expected = brute_next_palindrome(current)
        current_digits = next_palindrome(current_digits)
        assert current_digits == digits(expected)
        current = expected


def test_repeated_calls_on_same_input_are_deterministic():
    src = [1, 9, 8, 9, 1]
    first = next_palindrome(list(src))
    second = next_palindrome(list(src))
    assert first == second == [1, 9, 9, 9, 1]
