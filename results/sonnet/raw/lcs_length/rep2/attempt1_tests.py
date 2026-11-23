import pytest

from lcs_length import lcs_length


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
    [("", ""), ("", "abc"), ("abc", "")],
)
def test_empty_inputs(s, t):
    assert lcs_length(s, t) == 0


@pytest.mark.parametrize(
    "s,t,expected",
    [
        ("a", "a", 1),
        ("a", "b", 0),
        ("abc", "abc", 3),
        ("abc", "xyz", 0),
        ("ABC", "abc", 0),
        ("abcdef", "zcdemn", 3),
        ("abab", "baba", 3),
        ("abcxyz", "xyzabc", 3),
        ("abcd", "acbd", 1),
        ("aaaa", "aa", 2),
        ("aa", "aaaa", 2),
        ("xabcx", "yabcy", 3),
        ("zzabc", "abc", 3),
        ("abc", "abczz", 3),
        ("abcz", "abcy", 3),
        ("banana", "ananas", 5),
        (" a ", " ", 1),
        ("abcabcabc", "abc", 3),
        ("abxabcd", "abcd", 4),
        ("abcd", "abcdzabc", 4),
        ("abcxabc", "abcabc", 3),
        ("abcde", "edcba", 1),
        ("a b", "a  b", 2),
        ("a  b", "a b", 2),
        ("xaaay", "aaa", 3),
        ("abcdxabc", "abcdyabcd", 4),
        ("xabcdy", "abcd", 4),
    ],
)
def test_various(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s,t",
    [
        ("witch", "sandwich"),
        ("meow", "homeowner"),
        ("banana", "ananas"),
        ("abxabcd", "abcd"),
        ("", "x"),
    ],
)
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


def test_long_identical():
    s = "ab" * 50
    assert lcs_length(s, s) == 100


def test_long_partial_overlap():
    s = "a" * 30 + "b" * 10
    t = "b" * 5 + "a" * 20
    assert lcs_length(s, t) == 20


def test_unicode():
    assert lcs_length("héllo wörld", "xx wörld") == 6


@pytest.mark.parametrize("s,t", [(None, "abc"), ("abc", None), (None, None)])
def test_none_raises(s, t):
    with pytest.raises(TypeError):
        lcs_length(s, t)


def test_int_raises():
    with pytest.raises(TypeError):
        lcs_length(123, "123")
