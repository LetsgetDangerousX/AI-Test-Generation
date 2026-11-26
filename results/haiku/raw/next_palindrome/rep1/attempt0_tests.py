import random

import pytest

from next_palindrome import next_palindrome


def to_int(digits):
    return int("".join(str(d) for d in digits))


def to_digits(n):
    return [int(c) for c in str(n)]


def is_palindrome(digits):
    return list(digits) == list(digits)[::-1]


def brute_next(digits):
    """Reference oracle: smallest palindrome strictly greater than the input."""
    n = to_int(digits) + 1
    while True:
        s = str(n)
        if s == s[::-1]:
            return [int(c) for c in s]
        n += 1


def mirror(half_value, length):
    """Build a palindrome of the given length from its leading half."""
    s = str(half_value)
    if length % 2:
        return int(s + s[:-1][::-1])
    return int(s + s[::-1])


def reference_next(digits):
    """Independent integer-arithmetic reference for longer inputs."""
    length = len(digits)
    n = to_int(digits)
    half_len = (length + 1) // 2
    h = int("".join(str(d) for d in digits[:half_len]))
    candidate = mirror(h, length)
    if candidate > n:
        return to_digits(candidate)
    h += 1
    if len(str(h)) > half_len:
        return to_digits(10 ** length + 1)
    return to_digits(mirror(h, length))


def all_palindromes(length):
    """Yield every palindrome digit list of the given length with a nonzero lead digit."""
    half_len = (length + 1) // 2
    for h in range(10 ** (half_len - 1), 10 ** half_len):
        s = str(h)
        if length % 2:
            full = s + s[:-1][::-1]
        else:
            full = s + s[::-1]
        yield [int(c) for c in full]


# ---------- Spec example ----------

def test_spec_example():
    assert next_palindrome([1, 4, 9, 4, 1]) == [1, 5, 0, 5, 1]


# ---------- Single digit ----------

@pytest.mark.parametrize("digits, expected", [
    ([0], [1]),
    ([1], [2]),
    ([4], [5]),
    ([8], [9]),
])
def test_single_digit_increments(digits, expected):
    assert next_palindrome(digits) == expected


def test_single_nine_wraps_to_eleven():
    assert next_palindrome([9]) == [1, 1]


# ---------- Two and three digits ----------

@pytest.mark.parametrize("digits, expected", [
    ([1, 1], [2, 2]),
    ([8, 8], [9, 9]),
    ([1, 2, 1], [1, 3, 1]),
    ([8, 1, 8], [8, 2, 8]),
    ([9, 8, 9], [9, 9, 9]),
])
def test_small_non_carry_cases(digits, expected):
    assert next_palindrome(digits) == expected


@pytest.mark.parametrize("digits, expected", [
    ([9, 9], [1, 0, 0, 1]),
    ([1, 9, 1], [2, 0, 2]),
    ([9, 9, 9], [1, 0, 0, 1]),
])
def test_small_carry_cases(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- Even length ----------

@pytest.mark.parametrize("digits, expected", [
    ([1, 2, 2, 1], [1, 3, 3, 1]),
    ([1, 0, 0, 1], [1, 1, 1, 1]),
    ([1, 2, 3, 3, 2, 1], [1, 2, 4, 4, 2, 1]),
    ([1, 9, 9, 1], [2, 0, 0, 2]),
    ([2, 9, 9, 2], [3, 0, 0, 3]),
])
def test_even_length_cases(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- Odd length ----------

@pytest.mark.parametrize("digits, expected", [
    ([1, 2, 1], [1, 3, 1]),
    ([1, 2, 3, 2, 1], [1, 2, 4, 2, 1]),
    ([1, 9, 0, 9, 1], [1, 9, 1, 9, 1]),
    ([1, 9, 8, 9, 1], [1, 9, 9, 9, 1]),
    ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
])
def test_odd_length_cases(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- All nines ----------

@pytest.mark.parametrize("length", range(1, 9))
def test_all_nines_produce_power_of_ten_plus_one(length):
    expected = [1] + [0] * (length - 1) + [1]
    assert next_palindrome([9] * length) == expected


# ---------- Carry crossing the middle ----------

def test_carry_through_middle_skips_palindromes_with_leading_zeros():
    assert next_palindrome([1, 0, 9, 9, 0, 1]) == [1, 1, 0, 0, 1, 1]


def test_carry_through_long_block_of_nines_in_center():
    assert next_palindrome([1, 9, 9, 9, 9, 9, 1]) == [2, 0, 0, 0, 0, 0, 2]


def test_non_carry_skips_to_next_mirrored_value():
    assert next_palindrome([1, 0, 0, 0, 0, 1]) == [1, 0, 1, 1, 0, 1]


# ---------- Fixed longer inputs ----------

@pytest.mark.parametrize("digits, expected", [
    ([1, 2, 3, 4, 5, 4, 3, 2, 1], [1, 2, 3, 4, 6, 4, 3, 2, 1]),
    ([1, 2, 9, 2, 1], [1, 3, 0, 3, 1]),
    ([1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6, 8, 6, 5, 4, 3, 2, 1]),
    ([9] * 8, [1] + [0] * 7 + [1]),
])
def test_fixed_longer_cases(digits, expected):
    assert next_palindrome(digits) == expected


# ---------- Exhaustive checks against brute-force oracle ----------

@pytest.mark.parametrize("length", range(1, 6))
def test_exhaustive_against_brute_force(length):
    for digits in all_palindromes(length):
        result = next_palindrome(list(digits))
        expected = brute_next(digits)
        assert result == expected, f"input={digits}, got={result}, expected={expected}"


@pytest.mark.parametrize("length", range(1, 6))
def test_exhaustive_output_is_palindrome_and_strictly_greater(length):
    for digits in all_palindromes(length):
        result = next_palindrome(list(digits))
        assert is_palindrome(result), f"input={digits}, got={result}"
        assert to_int(result) > to_int(digits), f"input={digits}, got={result}"


@pytest.mark.parametrize("length", range(1, 6))
def test_exhaustive_length_preserved_unless_all_nines(length):
    for digits in all_palindromes(length):
        result = next_palindrome(list(digits))
        if all(d == 9 for d in digits):
            assert len(result) == length + 1
        else:
            assert len(result) == length


def test_returns_list_of_single_digits():
    result = next_palindrome([1, 2, 9, 2, 1])
    assert isinstance(result, list)
    assert all(isinstance(d, int) and 0 <= d <= 9 for d in result)


# ---------- Seeded randomized checks against reference ----------

@pytest.mark.parametrize("length", range(6, 31))
def test_seeded_random_palindromes_match_reference(length):
    rng = random.Random(20240601 + length)
    half_len = (length + 1) // 2
    for _ in range(20):
        half = [rng.randint(1, 9)] + [
            9 if rng.random() < 0.4 else rng.randint(0, 9)
            for _ in range(half_len - 1)
        ]
        digits = half + (half[:-1][::-1] if length % 2 else half[::-1])
        assert len(digits) == length
        result = next_palindrome(list(digits))
        assert result == reference_next(digits), f"input={digits}"
        assert is_palindrome(result)
        assert to_int(result) > to_int(digits)
