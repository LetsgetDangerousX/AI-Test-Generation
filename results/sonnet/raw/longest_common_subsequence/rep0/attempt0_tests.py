import pytest

from longest_common_subsequence import longest_common_subsequence as lcs


def is_subsequence(s, t):
    it = iter(t)
    return all(ch in it for ch in s)


def lcs_length(a, b):
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[-1]


@pytest.mark.parametrize(
    "a,b,expected",
    [
        ("", "", ""),
        ("abc", "", ""),
        ("", "abc", ""),
        ("abc", "abc", "abc"),
        ("abc", "def", ""),
        ("a", "a", "a"),
        ("a", "b", ""),
        ("abc", "xbz", "b"),
        ("abcdef", "ace", "ace"),
        ("ace", "abcdef", "ace"),
        ("aaaa", "aa", "aa"),
        ("aa", "aaaa", "aa"),
        ("abcd", "a", "a"),
        ("a", "bcda", "a"),
        ("abcd", "d", "d"),
        ("d", "abcd", "d"),
        ("abc", "abcdef", "abc"),
        ("def", "abcdef", "def"),
        ("AbC", "abc", "b"),
        ("a b", "a  b", "a b"),
        ("axbxc", "abc", "abc"),
        ("abc", "axbxc", "abc"),
        ("1234", "1224533324", "1234"),
    ],
)
def test_exact_unique_results(a, b, expected):
    assert lcs(a, b) == expected


@pytest.mark.parametrize(
    "a,b",
    [
        ("headache", "pentadactyl"),
        ("pentadactyl", "headache"),
        ("abc", "cba"),
        ("abcbdab", "bdcaba"),
        ("XMJYAUZ", "MZJAWXU"),
        ("AGGTAB", "GXTXAYB"),
        ("abab", "baba"),
        ("aab", "aba"),
        ("ab", "ba"),
        ("abcabc", "cbacba"),
        ("hello", "world"),
        ("thisisatest", "testing123"),
    ],
)
def test_result_is_optimal_common_subsequence(a, b):
    r = lcs(a, b)
    assert is_subsequence(r, a)
    assert is_subsequence(r, b)
    assert len(r) == lcs_length(a, b)


def test_spec_example_length():
    assert len(lcs("headache", "pentadactyl")) == 5


def test_known_lengths():
    assert len(lcs("abcbdab", "bdcaba")) == 4
    assert len(lcs("XMJYAUZ", "MZJAWXU")) == 4
    assert len(lcs("AGGTAB", "GXTXAYB")) == 4
    assert len(lcs("abc", "cba")) == 1


def test_symmetry_of_length():
    pairs = [("headache", "pentadactyl"), ("abcbdab", "bdcaba"), ("abc", "xyz")]
    for a, b in pairs:
        assert len(lcs(a, b)) == len(lcs(b, a))


def test_identical_strings_with_repeats():
    assert lcs("aabbcc", "aabbcc") == "aabbcc"


def test_returns_string_type():
    assert isinstance(lcs("abc", "abd"), str)
    assert isinstance(lcs("", "x"), str)


def test_does_not_mutate_or_depend_on_inputs_identity():
    a, b = "abcde", "ace"
    lcs(a, b)
    assert a == "abcde" and b == "ace"


def test_single_char_ties_pick_valid():
    r = lcs("ab", "ba")
    assert r in ("a", "b")


def test_repeated_char_different_counts():
    assert lcs("aaa", "aaaaa") == "aaa"
    assert lcs("aaaaa", "aaa") == "aaa"
