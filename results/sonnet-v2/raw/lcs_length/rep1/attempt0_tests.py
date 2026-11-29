import random

import pytest

from lcs_length import lcs_length


def brute_force(s, t):
    return max(
        (
            j - i
            for i in range(len(s))
            for j in range(i + 1, len(s) + 1)
            if s[i:j] in t
        ),
        default=0,
    )


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("witch", "sandwich", 2),
        ("meow", "homeowner", 4),
    ],
)
def test_specification_examples(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t",
    [
        ("", ""),
        ("", "abc"),
        ("abc", ""),
    ],
)
def test_empty_input_gives_zero(s, t):
    assert lcs_length(s, t) == 0


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("a", "a", 1),
        ("a", "b", 0),
        ("a", "xxa", 1),
        ("xxa", "a", 1),
        ("abc", "xyz", 0),
        ("abc", "abc", 3),
    ],
)
def test_basic_boundaries(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abcxx", "abcyy", 3),
        ("xxabc", "yyabc", 3),
        ("abcxx", "yyabc", 3),
        ("xxabc", "abcyy", 3),
        ("xxabcxx", "yyyyabcy", 3),
        ("zabcdy", "abcd", 4),
        ("abcd", "zabcdy", 4),
    ],
)
def test_match_at_various_positions(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abcde", "ace", 1),
        ("axbxc", "abc", 1),
        ("abXcd", "abYcd", 2),
        ("abc", "cba", 1),
    ],
)
def test_substring_must_be_contiguous(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abcdxab", "abcd", 4),
        ("abxabcd", "abcd", 4),
        ("abcd_ef", "ef#abcd", 4),
        ("ab_cdefg", "cdefg#ab", 5),
    ],
)
def test_longest_of_several_matches_is_returned(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("aaaa", "aa", 2),
        ("aa", "aaaa", 2),
        ("aaaaa", "aaaaa", 5),
        ("abab", "baba", 3),
        ("aabaaab", "aaa", 3),
    ],
)
def test_repeated_characters(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("ABC", "abc", 0),
        ("abCDe", "abcDe", 2),
        ("hello world", "o w", 3),
        ("a  b", "  ", 2),
        ("héllo", "hél", 3),
        ("αβγδ", "xβγx", 2),
        ("ab12!?cd", "zz12!?zz", 4),
    ],
)
def test_case_whitespace_and_unicode(s, t, expected):
    assert lcs_length(s, t) == expected


def test_long_strings():
    s = "a" * 100 + "b" * 50
    t = "c" * 20 + "a" * 70 + "c" * 20
    assert lcs_length(s, t) == 70


def test_result_is_int_when_no_match():
    result = lcs_length("abc", "def")
    assert type(result) is int
    assert result == 0


def test_repeated_calls_do_not_share_state():
    assert lcs_length("abcdef", "abcdef") == 6
    assert lcs_length("a", "a") == 1
    assert lcs_length("a", "b") == 0


@pytest.mark.parametrize("seed", range(20))
def test_matches_brute_force_and_is_symmetric(seed):
    rng = random.Random(seed)
    for _ in range(20):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 12)))
        t = "".join(rng.choice("abc") for _ in range(rng.randint(0, 12)))
        expected = brute_force(s, t)
        assert lcs_length(s, t) == expected
        assert lcs_length(t, s) == expected


@pytest.mark.parametrize(
    "s, t",
    [
        (None, "abc"),
        ("abc", None),
        (5, "abc"),
        ("abc", 5),
    ],
)
def test_non_sequence_input_raises_type_error(s, t):
    with pytest.raises(TypeError):
        lcs_length(s, t)
