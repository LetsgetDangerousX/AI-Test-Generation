from itertools import product

import pytest

from lcs_length import lcs_length


def brute_force(s, t):
    return max(
        (
            end - start
            for start in range(len(s))
            for end in range(start + 1, len(s) + 1)
            if s[start:end] in t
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
        ("a", "bab", 1),
        ("bab", "a", 1),
    ],
)
def test_single_character(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize("s", ["ab", "abc", "abcdefgh", "aaaa", "abab"])
def test_identical_strings_give_full_length(s):
    assert lcs_length(s, s) == len(s)


def test_no_common_characters():
    assert lcs_length("abc", "xyz") == 0


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abcdef", "abcxyz", 3),
        ("xyzdef", "abcdef", 3),
        ("xxabcyy", "zzabcww", 3),
        ("abc", "xxxab", 2),
        ("xxxab", "abc", 2),
        ("xxxxabc", "abc", 3),
        ("abc", "xxxxabc", 3),
    ],
)
def test_match_at_various_positions(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abcde", "axbxcxdxe", 1),
        ("ab", "a_b", 1),
        ("abXcd", "abYcd", 2),
        ("abc", "cba", 1),
    ],
)
def test_substring_must_be_contiguous(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("ab_cdef", "abZcdef", 4),
        ("abcd_ef", "abcdZef", 4),
        ("abcXde", "deYabc", 3),
        ("deXabc", "abcYde", 3),
    ],
)
def test_longest_of_several_matches_is_returned(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("aaaa", "aa", 2),
        ("aa", "aaaa", 2),
        ("aaa", "aaaaa", 3),
        ("ababab", "babab", 5),
        ("aabaaab", "aaa", 3),
    ],
)
def test_repeated_characters(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("ABC", "abc", 0),
        ("aBc", "abc", 1),
    ],
)
def test_comparison_is_case_sensitive(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("hello world", "o w", 3),
        ("a  b", "x  y", 2),
        ("héllo", "hél", 3),
        ("αβγδ", "xβγy", 2),
        ("12\n34", "2\n3", 3),
    ],
)
def test_whitespace_and_unicode(s, t, expected):
    assert lcs_length(s, t) == expected


def test_long_identical_strings():
    assert lcs_length("a" * 200, "a" * 200) == 200


def test_long_embedded_match():
    common = "abcde" * 20
    assert lcs_length("x" * 50 + common, common + "y" * 50) == 100


def test_all_small_binary_strings_match_brute_force():
    strings = [
        "".join(chars)
        for length in range(5)
        for chars in product("ab", repeat=length)
    ]
    for s, t in product(strings, repeat=2):
        assert lcs_length(s, t) == brute_force(s, t), (s, t)


@pytest.mark.parametrize(
    "s, t",
    [
        (None, "abc"),
        ("abc", None),
        (123, "abc"),
        ("abc", 123),
    ],
)
def test_non_sequence_input_raises_type_error(s, t):
    with pytest.raises(TypeError):
        lcs_length(s, t)
