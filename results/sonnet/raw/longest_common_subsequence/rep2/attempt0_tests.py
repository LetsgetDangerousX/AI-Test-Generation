import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(s, t):
    it = iter(t)
    return all(ch in it for ch in s)


def lcs_len(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            if a[i] == b[j]:
                dp[i][j] = 1 + dp[i + 1][j + 1]
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])
    return dp[0][0]


@pytest.mark.parametrize(
    "a,b,expected",
    [
        ("", "", ""),
        ("", "abc", ""),
        ("abc", "", ""),
        ("abc", "def", ""),
        ("a", "a", "a"),
        ("a", "b", ""),
        ("abc", "abc", "abc"),
        ("abc", "xbz", "b"),
        ("aaa", "aa", "aa"),
        ("abcd", "a", "a"),
        ("abcd", "d", "d"),
        ("a", "xyza", "a"),
        ("abcde", "ace", "ace"),
        ("ace", "abcde", "ace"),
        ("xaybzc", "abc", "abc"),
        ("abc", "xaybzc", "abc"),
        ("aaaa", "aaaa", "aaaa"),
        ("hello", "hello world", "hello"),
        ("AbC", "abc", "b"),
        ("a b", "a  b", "a b"),
        ("12345", "135", "135"),
    ],
)
def test_exact_unambiguous(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a,b",
    [
        ("headache", "pentadactyl"),
        ("abc", "cba"),
        ("ab", "ba"),
        ("abcbdab", "bdcaba"),
        ("AGGTAB", "GXTXAYB"),
        ("abcabc", "acbacb"),
        ("aab", "aba"),
        ("xyz", "zyx"),
        ("abab", "baba"),
        ("aXbXc", "XaXbc"),
    ],
)
def test_optimal_length_and_validity(a, b):
    r = longest_common_subsequence(a, b)
    assert len(r) == lcs_len(a, b)
    assert is_subsequence(r, a)
    assert is_subsequence(r, b)


def test_spec_example_length():
    r = longest_common_subsequence("headache", "pentadactyl")
    assert len(r) == 5
    assert is_subsequence(r, "headache")
    assert is_subsequence(r, "pentadactyl")


@pytest.mark.parametrize(
    "a,b",
    [("abcde", "xbdy"), ("banana", "atana"), ("xmjyauz", "mzjawxu")],
)
def test_symmetric_length(a, b):
    assert len(longest_common_subsequence(a, b)) == len(longest_common_subsequence(b, a))
    assert len(longest_common_subsequence(a, b)) == lcs_len(a, b)


def test_returns_string():
    assert isinstance(longest_common_subsequence("abc", "abc"), str)
    assert isinstance(longest_common_subsequence("abc", "xyz"), str)


def test_inputs_not_mutated_and_repeatable():
    a, b = "abcdef", "acf"
    r1 = longest_common_subsequence(a, b)
    r2 = longest_common_subsequence(a, b)
    assert r1 == r2 == "acf"
    assert (a, b) == ("abcdef", "acf")


@pytest.mark.parametrize("a,b", [(None, "a"), ("a", None), (1, "a")])
def test_invalid_types_raise_or_empty(a, b):
    # Falsy inputs (None) return ''; non-subscriptable truthy ints raise TypeError.
    if a is None or b is None:
        assert longest_common_subsequence(a, b) == ""
    else:
        with pytest.raises(TypeError):
            longest_common_subsequence(a, b)
