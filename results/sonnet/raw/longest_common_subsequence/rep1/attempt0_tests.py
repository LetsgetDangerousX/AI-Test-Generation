import itertools

import pytest

from longest_common_subsequence import longest_common_subsequence as lcs


def is_subseq(s, t):
    it = iter(t)
    return all(ch in it for ch in s)


def dp_len(a, b):
    m, n = len(a), len(b)
    t = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            if a[i] == b[j]:
                t[i + 1][j + 1] = t[i][j] + 1
            else:
                t[i + 1][j + 1] = max(t[i][j + 1], t[i + 1][j])
    return t[m][n]


@pytest.mark.parametrize(
    "a,b",
    [("", ""), ("abc", ""), ("", "abc"), ("", "x")],
)
def test_empty_inputs(a, b):
    assert lcs(a, b) == ""


@pytest.mark.parametrize(
    "a,b,expected",
    [
        ("a", "a", "a"),
        ("abc", "abc", "abc"),
        ("abc", "xyz", ""),
        ("abcdef", "ace", "ace"),
        ("ace", "abcdef", "ace"),
        ("aaa", "aa", "aa"),
        ("aa", "aaa", "aa"),
        ("banana", "bnn", "bnn"),
        ("abc", "abcd", "abc"),
        ("xabc", "abc", "abc"),
        ("abcx", "abc", "abc"),
        ("axbxc", "abc", "abc"),
        ("a", "b", ""),
        ("hello", "hello world", "hello"),
        ("AbC", "abc", "b"),
        ("a b", "a b", "a b"),
    ],
)
def test_unique_results(a, b, expected):
    assert lcs(a, b) == expected


def test_single_common_char_at_ends():
    assert lcs("axx", "yya") == "a"
    assert lcs("xxa", "ayy") == "a"


def test_example_from_spec():
    r = lcs("headache", "pentadactyl")
    assert len(r) == 5
    assert is_subseq(r, "headache")
    assert is_subseq(r, "pentadactyl")


@pytest.mark.parametrize(
    "a,b,length",
    [
        ("abc", "cba", 1),
        ("abcbdab", "bdcaba", 4),
        ("AGGTAB", "GXTXAYB", 4),
        ("ABCDGH", "AEDFHR", 3),
        ("abab", "baba", 3),
        ("abcabc", "acbacb", 4),
    ],
)
def test_ambiguous_cases_length_and_validity(a, b, length):
    r = lcs(a, b)
    assert len(r) == length
    assert is_subseq(r, a)
    assert is_subseq(r, b)


def test_matches_reference_on_all_small_strings():
    words = [
        "".join(p)
        for n in range(0, 5)
        for p in itertools.product("ab", repeat=n)
    ]
    for a in words:
        for b in words:
            r = lcs(a, b)
            assert len(r) == dp_len(a, b), (a, b, r)
            assert is_subseq(r, a), (a, b, r)
            assert is_subseq(r, b), (a, b, r)


def test_three_letter_alphabet_samples():
    pairs = [
        ("abcabc", "bcaacb"),
        ("cabbac", "abcabc"),
        ("aabbcc", "ccbbaa"),
        ("abcab", "cabca"),
    ]
    for a, b in pairs:
        r = lcs(a, b)
        assert len(r) == dp_len(a, b)
        assert is_subseq(r, a) and is_subseq(r, b)


def test_symmetric_length():
    a, b = "thequickfox", "quietfax"
    assert len(lcs(a, b)) == len(lcs(b, a)) == dp_len(a, b)


def test_inputs_not_mutated_and_returns_str():
    a, b = "abc", "bcd"
    r = lcs(a, b)
    assert isinstance(r, str)
    assert r == "bc"
    assert (a, b) == ("abc", "bcd")
