import random

import pytest

from next_palindrome import next_palindrome


def to_digits(n):
    return [int(c) for c in str(n)]


def palindromes_of_length(length):
    """Yield every palindrome with exactly `length` digits (no leading zero unless length == 1)."""
    half = (length + 1) // 2
    low = 0 if length == 1 else 10 ** (half - 1)
    for prefix in range(low, 10 ** half):
        s = str(prefix)
        tail = s[::-1] if length % 2 == 0 else s[:-1][::-1]
        yield [int(c) for c in s + tail]


def brute_next(digits):
    """Reference: scan upward from the value until a palindrome is found."""
    candidate = int("".join(map(str, digits))) + 1
    while True:
        s = str(candidate)
        if s == s[::-1]:
            return to_digits(candidate)
        candidate += 1


def reference_next(digits):
    """Independent reference using the classic mirror-the-left-half method."""
    n = len(digits)
    original = int("".join(map(str, digits)))
    half_len = (n + 1) // 2
    prefix = int("".join(map(str, digits[:half_len])))

    def build(p):
        s = str(p)
        tail = s[::-1] if n % 2 == 0 else s[:-1][::-1]
        return [int(c) for c in s + tail]

    candidate = build(prefix)
    if int("".join(map(str, candidate))) > original:
        return candidate
    prefix += 1
    if len(str(prefix)) > half_len:
        return [1] + [0] * (n - 1) + [1]
    return build(prefix)


KNOWN_CASES = [
    ([1], [2]),
    ([0], [1]),
    ([8], [9]),
    ([9], [1, 1]),
    ([1, 1], [2, 2]),
    ([8, 8], [9, 9]),
    ([9, 9], [1, 0, 1]),
    ([1, 0, 1], [1, 1, 1]),
    ([1, 2, 1], [1, 3, 1]),
    ([2, 1, 2], [2, 2, 2]),
    ([1, 9, 1], [2, 0, 2]),
    ([9, 8, 9], [9, 9, 9]),
    ([4, 9, 4], [5, 0, 5]),
    ([8, 0, 8], [8, 1, 8]),
    ([1, 2, 2, 1], [1, 3, 3, 1]),
    ([1, 9, 9, 1], [2, 0, 0, 2]),
    ([2, 9, 9, 2], [3, 0, 0, 3]),
    ([1, 0, 0, 0, 1], [1, 0, 1, 0, 1]),
    ([1, 9, 8, 9, 1], [1, 9, 9, 9, 1]),
    ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
    ([9, 9, 8, 9, 9], [9, 9, 9, 9, 9]),
    ([1, 4, 9, 4, 1], [1, 5, 0, 5, 1]),  # spec example
    ([9, 9, 9], [1, 0, 0, 1]),
    ([9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
    ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 0, 1]),
]


@pytest.mark.parametrize(
    "digits, expected",
    KNOWN_CASES,
    ids=[f"case{i}" for i in range(len(KNOWN_CASES))],
)
def test_known_examples(digits, expected):
    assert next_palindrome(list(digits)) == expected


@pytest.mark.parametrize("length", range(1, 11))
def test_all_nines_wraps_to_longer_palindrome(length):
    expected = [1] + [0] * (length - 1) + [1]
    assert next_palindrome([9] * length) == expected


@pytest.mark.parametrize("length", range(1, 6))
def test_exhaustive_palindromes_match_brute_force(length):
    for pal in palindromes_of_length(length):
        assert next_palindrome(list(pal)) == brute_next(pal), pal


def test_random_palindromes_match_reference():
    rng = random.Random(20240601)
    for _ in range(500):
        length = rng.randint(1, 60)
        half_len = (length + 1) // 2
        choices = [0, 1, 8, 9, 9, 9, rng.randint(0, 9)]
        half = [rng.choice(choices) for _ in range(half_len)]
        if length > 1 and half[0] == 0:
            half[0] = rng.randint(1, 9)
        tail = half[:-1][::-1] if length % 2 else half[::-1]
        pal = half + tail

        result = next_palindrome(list(pal))

        assert result == reference_next(pal), pal
        assert result == result[::-1], pal
        if set(pal) == {9}:
            assert len(result) == length + 1
        else:
            assert len(result) == length


def test_very_long_all_nines():
    n = 1000
    assert next_palindrome([9] * n) == [1] + [0] * (n - 1) + [1]


def test_very_long_palindrome_matches_reference():
    n = 1000
    pal = [1] + [0] * (n - 2) + [1]
    assert next_palindrome(list(pal)) == reference_next(pal)


def test_returns_list_of_ints():
    result = next_palindrome([1, 2, 1])
    assert isinstance(result, list)
    assert all(type(x) is int for x in result)
    assert result == [1, 3, 1]
