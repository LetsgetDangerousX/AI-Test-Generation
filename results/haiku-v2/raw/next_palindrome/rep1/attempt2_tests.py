import random

import pytest

from next_palindrome import next_palindrome


DIGIT_POOL = [0, 1, 8, 9, 9, 9]


def _to_int(digits):
    return int("".join(str(d) for d in digits))


def _brute_next(value):
    m = value + 1
    while str(m) != str(m)[::-1]:
        m += 1
    return m


def _reference_next(digits):
    n = len(digits)
    h = (n + 1) // 2
    left = int("".join(str(d) for d in digits[:h])) + 1
    s = str(left)
    if len(s) > h:
        return [1] + [0] * (n - 1) + [1]
    if n % 2 == 0:
        full = s + s[::-1]
    else:
        full = s + s[-2::-1]
    return [int(c) for c in full]


def _random_palindrome(rng, length):
    h = (length + 1) // 2
    half = [rng.randint(1, 9)] + [rng.choice(DIGIT_POOL) for _ in range(h - 1)]
    mirror = half[: length // 2][::-1]
    return half + mirror


# ---------- Spec example ----------

def test_spec_example():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


# ---------- Single digit cases ----------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([0], [1]),
        ([1], [2]),
        ([4], [5]),
        ([8], [9]),
        ([9], [1, 1]),
    ],
)
def test_single_digit(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- Two and three digit cases ----------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([0, 0], [1, 1]),
        ([1, 1], [2, 2]),
        ([8, 8], [9, 9]),
        ([9, 9], [1, 0, 1]),
        ([1, 0, 1], [1, 1, 1]),
        ([1, 9, 1], [2, 0, 2]),
        ([9, 1, 9], [9, 2, 9]),
        ([9, 8, 9], [9, 9, 9]),
        ([9, 9, 9], [1, 0, 0, 1]),
        ([9, 0, 9], [9, 1, 9]),
    ],
)
def test_short_palindromes(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- Even length, middle carry and no carry ----------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([2, 9, 9, 2], [3, 0, 0, 3]),
        ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
        ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
        ([3, 4, 4, 3], [3, 5, 5, 3]),
        ([1, 8, 8, 1], [1, 9, 9, 1]),
        ([9, 1, 1, 9], [9, 2, 2, 9]),
        ([1, 0, 0, 1], [1, 1, 1, 1]),
        ([2, 0, 0, 2], [2, 1, 1, 2]),
    ],
)
def test_even_length(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- Odd length, middle carry and no carry ----------

@pytest.mark.parametrize(
    "digits, expected",
    [
        ([1, 2, 1], [1, 3, 1]),
        ([1, 0, 0, 0, 1], [1, 0, 1, 0, 1]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([9, 9, 8, 9, 9], [9, 9, 9, 9, 9]),
        ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
        ([2, 9, 8, 9, 2], [2, 9, 9, 9, 2]),
        ([5, 0, 5], [5, 1, 5]),
        ([1, 2, 0, 2, 1], [1, 2, 1, 2, 1]),
        ([1, 9, 0, 9, 1], [1, 9, 1, 9, 1]),
    ],
)
def test_odd_length(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- All nines boundary: length grows by exactly one ----------

@pytest.mark.parametrize("length", range(1, 16))
def test_all_nines_grows_by_one(length):
    expected = [1] + [0] * (length - 1) + [1]
    result = next_palindrome([9] * length)
    assert result == expected
    assert len(result) == length + 1


def test_large_all_nines_grows_by_one():
    result = next_palindrome([9] * 200)
    assert result == [1] + [0] * 199 + [1]


# ---------- Large inputs with a single middle increment ----------

def test_large_odd_length_middle_increment():
    digits = [1] + [0] * 99 + [1]
    expected = list(digits)
    expected[50] = 1
    assert next_palindrome(digits) == expected


def test_large_even_length_middle_increment():
    digits = [1] + [0] * 98 + [1]
    expected = list(digits)
    expected[49] = 1
    expected[50] = 1
    assert next_palindrome(digits) == expected


# ---------- Length is preserved unless all nines ----------

@pytest.mark.parametrize(
    "digits",
    [
        [1, 0, 1],
        [5, 5],
        [1, 2, 3, 2, 1],
        [7, 1, 2, 1, 7],
        [3, 4, 4, 3],
    ],
)
def test_length_preserved_when_not_all_nines(digits):
    assert len(next_palindrome(digits)) == len(digits)


# ---------- Exhaustive check against brute force for small palindromes ----------

def test_all_palindromes_below_10000_match_brute_force():
    for value in range(10000):
        s = str(value)
        if s != s[::-1]:
            continue
        digits = [int(c) for c in s]
        expected = [int(c) for c in str(_brute_next(value))]
        assert next_palindrome(digits) == expected, f"failed for input {value}"


# ---------- Seeded random palindromes against independent reference ----------

@pytest.mark.parametrize("length", range(1, 41))
def test_random_palindromes_match_reference(length):
    rng = random.Random(1000 + length)
    for _ in range(25):
        digits = _random_palindrome(rng, length)
        assert next_palindrome(list(digits)) == _reference_next(digits), (
            f"failed for input {digits}"
        )


# ---------- Output properties on seeded random palindromes ----------

@pytest.mark.parametrize("length", range(1, 21))
def test_output_properties(length):
    rng = random.Random(77 + length)
    for _ in range(20):
        digits = _random_palindrome(rng, length)
        result = next_palindrome(list(digits))
        assert isinstance(result, list)
        assert all(isinstance(d, int) and 0 <= d <= 9 for d in result)
        assert result == result[::-1], "output must be a palindrome"
        assert _to_int(result) > _to_int(digits), "output must be strictly greater"
        assert len(result) in (length, length + 1)


# ---------- Consecutive palindromes chain correctly ----------

def test_repeated_application_walks_palindrome_sequence():
    expected_sequence = [9, 11, 22, 33, 44, 55, 66, 77, 88, 99, 101, 111]
    current = [9]
    for expected in expected_sequence[1:]:
        current = next_palindrome(current)
        assert _to_int(current) == expected
