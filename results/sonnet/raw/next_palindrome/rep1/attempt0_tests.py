import pytest

from next_palindrome import next_palindrome


def to_digits(n):
    return [int(c) for c in str(n)]


def to_int(digits):
    return int("".join(map(str, digits)))


def is_pal(n):
    s = str(n)
    return s == s[::-1]


@pytest.mark.parametrize(
    "inp, expected",
    [
        ([1, 4, 9, 4, 1], [1, 5, 0, 5, 1]),
        ([1], [2]),
        ([8], [9]),
        ([0], [1]),
        ([9], [1, 1]),
        ([1, 1], [2, 2]),
        ([8, 8], [9, 9]),
        ([9, 9], [1, 0, 1]),
        ([1, 2, 1], [1, 3, 1]),
        ([1, 9, 1], [2, 0, 2]),
        ([8, 9, 8], [9, 0, 9]),
        ([9, 9, 9], [1, 0, 0, 1]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([1, 8, 8, 1], [1, 9, 9, 1]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([8, 9, 9, 8], [9, 0, 0, 9]),
        ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
        ([4, 5, 9, 5, 4], [4, 6, 0, 6, 4]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
        ([9, 9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 0, 1]),
        ([1, 0, 0, 1], [1, 1, 1, 1]),
        ([1, 0, 0, 0, 1], [1, 0, 1, 0, 1]),
        ([3, 9, 9, 9, 9, 3], [4, 0, 0, 0, 0, 4]),
        ([2, 3, 9, 9, 3, 2], [2, 4, 0, 0, 4, 2]),
    ],
)
def test_known_cases(inp, expected):
    assert next_palindrome(list(inp)) == expected


def test_returns_same_list_without_overflow():
    lst = [1, 2, 1]
    result = next_palindrome(lst)
    assert result is lst
    assert lst == [1, 3, 1]


def test_overflow_length_increases():
    result = next_palindrome([9, 9, 9, 9, 9, 9, 9])
    assert len(result) == 8
    assert result == [1, 0, 0, 0, 0, 0, 0, 1]


def test_matches_bruteforce_for_all_palindromes_up_to_five_digits():
    pals = [n for n in range(1, 100000) if is_pal(n)]
    for cur, nxt in zip(pals, pals[1:]):
        assert next_palindrome(to_digits(cur)) == to_digits(nxt), cur


def test_result_is_palindrome_and_digits_valid():
    for n in [121, 1991, 12921, 99899, 989989, 1234321]:
        assert is_pal(n)
        out = next_palindrome(to_digits(n))
        assert out == out[::-1]
        assert all(0 <= d <= 9 for d in out)
        assert to_int(out) > n


def test_large_palindrome_with_middle_carry():
    inp = [1] + [9] * 10 + [1]
    expected = [2] + [0] * 10 + [2]
    assert next_palindrome(inp) == expected


def test_large_all_nines():
    inp = [9] * 20
    assert next_palindrome(inp) == [1] + [0] * 19 + [1]
