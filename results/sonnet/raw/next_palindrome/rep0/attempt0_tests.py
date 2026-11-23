import pytest

from next_palindrome import next_palindrome


def to_digits(n):
    return [int(c) for c in str(n)]


@pytest.mark.parametrize(
    "inp, expected",
    [
        ([1, 4, 9, 4, 1], [1, 5, 0, 5, 1]),
        ([1], [2]),
        ([0], [1]),
        ([8], [9]),
        ([9], [1, 1]),
        ([1, 1], [2, 2]),
        ([8, 8], [9, 9]),
        ([9, 9], [1, 0, 1]),
        ([1, 0, 1], [1, 1, 1]),
        ([1, 2, 3, 2, 1], [1, 2, 4, 2, 1]),
        ([1, 2, 9, 2, 1], [1, 3, 0, 3, 1]),
        ([1, 9, 1], [2, 0, 2]),
        ([9, 9, 9], [1, 0, 0, 1]),
        ([1, 2, 2, 1], [1, 3, 3, 1]),
        ([1, 2, 3, 3, 2, 1], [1, 2, 4, 4, 2, 1]),
        ([1, 9, 9, 1], [2, 0, 0, 2]),
        ([8, 9, 9, 8], [9, 0, 0, 9]),
        ([1, 2, 9, 9, 2, 1], [1, 3, 0, 0, 3, 1]),
        ([9, 9, 9, 9], [1, 0, 0, 0, 1]),
        ([9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 1]),
        ([9, 9, 9, 9, 9, 9], [1, 0, 0, 0, 0, 0, 1]),
        ([1, 9, 9, 9, 9, 1], [2, 0, 0, 0, 0, 2]),
        ([3, 9, 9, 9, 3], [4, 0, 0, 0, 4]),
        ([9, 8, 9], [9, 9, 9]),
        ([9, 0, 9], [9, 1, 9]),
    ],
)
def test_next_palindrome_exact(inp, expected):
    assert next_palindrome(list(inp)) == expected


def test_overflow_length_increases():
    result = next_palindrome([9, 9, 9, 9, 9, 9, 9])
    assert result == [1, 0, 0, 0, 0, 0, 0, 1]
    assert len(result) == 8


def test_no_overflow_keeps_length():
    inp = [9, 8, 9]
    assert len(next_palindrome(list(inp))) == 3


def test_returns_list_of_ints():
    result = next_palindrome([1, 2, 1])
    assert isinstance(result, list)
    assert all(isinstance(d, int) for d in result)


def test_matches_brute_force_sequence():
    # Walk through all palindromes from 1 up to ~20000 and compare to brute force.
    pals = [n for n in range(1, 20002) if str(n) == str(n)[::-1]]
    for cur, nxt in zip(pals, pals[1:]):
        assert next_palindrome(to_digits(cur)) == to_digits(nxt), cur


@pytest.mark.parametrize("n", [99999, 999999, 9999999, 10001, 123321, 12921, 199991])
def test_matches_brute_force_selected(n):
    m = n + 1
    while str(m) != str(m)[::-1]:
        m += 1
    assert next_palindrome(to_digits(n)) == to_digits(m)


def test_result_is_palindrome_and_greater():
    for n in [121, 1331, 98789, 9449, 595, 9889]:
        res = next_palindrome(to_digits(n))
        assert res == res[::-1]
        assert int("".join(map(str, res))) > n
