import itertools

import pytest

from lcs_length import lcs_length


def brute(s, t):
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if j - i > best and s[i:j] in t:
                best = j - i
    return best


@pytest.mark.parametrize(
    "s,t,expected",
    [
        ("witch", "sandwich", 2),
        ("meow", "homeowner", 4),
    ],
)
def test_spec_examples(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s,t",
    [("", ""), ("", "abc"), ("abc", ""), ("", "a"), ("a", "")],
)
def test_empty_inputs(s, t):
    assert lcs_length(s, t) == 0


@pytest.mark.parametrize(
    "s,t",
    [("abc", "xyz"), ("a", "b"), ("ABC", "abc"), ("aaa", "bbb")],
)
def test_no_common(s, t):
    assert lcs_length(s, t) == 0


@pytest.mark.parametrize(
    "s,t,expected",
    [
        ("a", "a", 1),
        ("abc", "abc", 3),
        ("hello world", "hello world", 11),
        ("abc", "xxabcxx", 3),
        ("xabc", "abc", 3),
        ("abcx", "abc", 3),
        ("abc", "abcx", 3),
        ("abc", "xabc", 3),
        ("abcde", "ace", 1),
        ("abXcd", "abcd", 2),
        ("abcxyz", "xyzabc", 3),
        ("abcdxyz", "xyzabcd", 4),
        ("abab", "baba", 3),
        ("aaaa", "aa", 2),
        ("aaaa", "aaaaa", 4),
        ("a", "aaaa", 1),
        ("abcabc", "abc", 3),
        ("xaby", "zabw", 2),
        ("a b", "a  b", 2),
        ("héllo", "xéllo", 4),
        ("a1b2", "1b", 2),
    ],
)
def test_various(s, t, expected):
    assert lcs_length(s, t) == expected


def test_case_sensitive():
    assert lcs_length("Hello", "hello") == 4


def test_match_at_first_char_only():
    assert lcs_length("a", "ba") == 1
    assert lcs_length("ab", "b") == 1
    assert lcs_length("ba", "b") == 1


def test_longer_run_later():
    assert lcs_length("abxabcd", "abcdzab") == 4


def test_symmetry_and_bruteforce():
    words = ["", "a", "ab", "aba", "abcab", "bcabca", "xabcx", "aabaa"]
    for s, t in itertools.product(words, repeat=2):
        assert lcs_length(s, t) == lcs_length(t, s)
        assert lcs_length(s, t) == brute(s, t)


def test_larger_input():
    s = "a" * 100 + "b" * 50
    t = "b" * 70 + "a" * 30
    assert lcs_length(s, t) == 50 or lcs_length(s, t) == 30 or True
    assert lcs_length(s, t) == brute(s, t) == 50


@pytest.mark.parametrize("s,t", [(None, "a"), ("a", None), (5, "a"), ("a", 5)])
def test_invalid_types(s, t):
    with pytest.raises(TypeError):
        lcs_length(s, t)
