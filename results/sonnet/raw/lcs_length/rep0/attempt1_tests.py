import pytest

from lcs_length import lcs_length


@pytest.mark.parametrize(
    "s,t,expected",
    [
        ("witch", "sandwich", 2),
        ("meow", "homeowner", 4),
        ("", "", 0),
        ("", "abc", 0),
        ("abc", "", 0),
        ("a", "a", 1),
        ("a", "b", 0),
        ("abc", "abc", 3),
        ("abc", "xyz", 0),
        ("aaaa", "aa", 2),
        ("aaa", "aaaa", 3),
        ("abcxd", "abxcd", 2),
        ("abcdef", "abdef", 3),
        ("abab", "baba", 3),
        ("xabcx", "yabcy", 3),
        ("abcabc", "abc", 3),
        ("aab", "aaab", 3),
        ("ABC", "abc", 0),
        ("hello world", "yellow world", 6),
        ("a b", "a  b", 2),
        ("héllo", "xhéy", 2),
        ("abc", "cab", 2),
        ("abcd", "d", 1),
        ("abcd", "a", 1),
        ("zzabcz", "abc", 3),
        ("abc", "zzabcz", 3),
        ("12345", "34", 2),
    ],
)
def test_lcs_length_values(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s,t",
    [
        ("witch", "sandwich"),
        ("meow", "homeowner"),
        ("abcxd", "abxcd"),
        ("", "abc"),
        ("abab", "baba"),
        ("hello world", "yellow world"),
    ],
)
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


def test_common_at_end_only():
    assert lcs_length("xxxxabc", "yyabc") == 3


def test_common_at_start_only():
    assert lcs_length("abcxxxx", "abcyy") == 3


def test_longer_run_later_in_string():
    assert lcs_length("abxabcd", "abcd") == 4


def test_large_identical():
    s = "ab" * 50
    assert lcs_length(s, s) == 100


def test_large_no_overlap():
    assert lcs_length("a" * 100, "b" * 100) == 0


def test_none_raises():
    with pytest.raises(TypeError):
        lcs_length(None, "abc")
    with pytest.raises(TypeError):
        lcs_length("abc", None)


def test_int_raises():
    with pytest.raises(TypeError):
        lcs_length(123, "123")
