import pytest

from next_palindrome import next_palindrome


@pytest.mark.parametrize(
    "inp, expected",
    [
        ([1, 4, 9, 4, 1], [1, 5, 0, 5, 1]),
        ([1], [2]),
        ([0], [1]),
        ([8], [9]),
        ([1, 1], [2, 2]),
        ([8, 8], [9, 9]),
        ([1, 2, 1], [1, 3, 1]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([1, 9, 1], [2, 0, 2]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([3, 9, 9, 3], [4, 0, 0, 4]),
        ([8, 9, 8], [9, 0, 9]),
        ([8, 9, 9, 8], [9, 0, 0, 9]),
        ([1, 9, 9, 9, 1], [2, 0, 0, 0, 2]),
        ([1, 2, 9, 2, 1], [1, 3, 0, 3, 1]),
        ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
        ([5, 0, 5], [5, 1, 5]),
    ],
)
def test_next_palindrome_values(inp, expected):
    assert next_palindrome(list(inp)) == expected


@pytest.mark.parametrize(
    "inp, expected",
    [
        ([9], [1, 1]),
        ([9, 9], [1, 0, 1]),
        ([9, 9, 9], [1, 0, 0, 1]),
        ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
        ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
        ([9, 9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 0, 1]),
    ],
)
def test_all_nines_grows_length(inp, expected):
    assert next_palindrome(list(inp)) == expected


def test_returns_same_list_object_in_place():
    data = [1, 2, 1]
    result = next_palindrome(data)
    assert result is data
    assert data == [1, 3, 1]


def test_length_preserved_when_not_all_nines():
    assert len(next_palindrome([9, 8, 9])) == 3


def test_result_is_palindrome_and_integer_plus_delta():
    data = [1, 0, 9, 9, 0, 1]
    result = next_palindrome(list(data))
    assert result == result[::-1]
    assert result == [1, 1, 0, 0, 1, 1]


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_iterating_gives_increasing_palindromes(n):
    # Starting from 1-digit palindromes, repeated calls yield the next palindromes
    cur = [1] * n
    for _ in range(30):
        nxt = next_palindrome(list(cur))
        a = int("".join(map(str, cur)))
        b = int("".join(map(str, nxt)))
        assert b > a
        assert nxt == nxt[::-1]
        # no palindrome strictly between a and b
        for k in range(a + 1, min(b, a + 2000)):
            s = str(k)
            assert s != s[::-1]
        cur = nxt
