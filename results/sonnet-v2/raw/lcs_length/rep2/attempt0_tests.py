import random

import pytest

from lcs_length import lcs_length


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
def test_empty_inputs_give_zero(s, t):
    assert lcs_length(s, t) == 0


@pytest.mark.parametrize(
    "s, t",
    [
        ("a", "b"),
        ("abc", "xyz"),
        ("aaaa", "bbbbbb"),
        ("abc", "ABC"),
    ],
)
def test_no_common_characters_gives_zero(s, t):
    assert lcs_length(s, t) == 0


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("a", "a", 1),
        ("a", "xyzabc", 1),
        ("xyzabc", "c", 1),
        ("abc", "cba", 1),
    ],
)
def test_single_character_matches(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize("text", ["ab", "abcdef", "aaaaa", "hello world"])
def test_identical_strings_give_full_length(text):
    assert lcs_length(text, text) == len(text)


@pytest.mark.parametrize(
    "s, t, expected",
    [
        # match at start of both
        ("abcxx", "abcyy", 3),
        # match at end of both
        ("xxabc", "yyabc", 3),
        # start of s, end of t
        ("abcxx", "yyabc", 3),
        # end of s, start of t
        ("xxabc", "abcyy", 3),
        # match in the middle
        ("xxabcxx", "yyabcyy", 3),
    ],
)
def test_match_position(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abcde", "abXde", 2),
        ("abcXdef", "abcYdef", 3),
        ("axbxcxd", "abcd", 1),
        ("abcdef", "acebdf", 1),
    ],
)
def test_substring_must_be_contiguous(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        # longest run comes first
        ("abcdZxy", "abcdQxy", 4),
        # longest run comes last
        ("xyZabcd", "xyQabcd", 4),
        # runs appear in a different order in each string
        ("abcd__xy", "xy##abcd", 4),
    ],
)
def test_longest_of_several_common_runs(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("aaa", "aaaaa", 3),
        ("aaaaa", "aaa", 3),
        ("abab", "baba", 3),
        ("aabaaa", "aaab", 3),
        ("mississippi", "issip", 5),
    ],
)
def test_repeated_characters(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("abc", "xxabcxx", 3),
        ("xxabcxx", "abc", 3),
    ],
)
def test_one_string_contained_in_other(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize(
    "s, t, expected",
    [
        ("HelloWorld", "helloworld", 4),
        ("a b c", "x b y", 3),
        ("12345", "99234", 3),
        ("héllo", "xhéllx", 4),
        ("😀😁😂", "x😁😂y", 2),
        ("line\nnext", "e\nn", 3),
    ],
)
def test_case_whitespace_and_unicode(s, t, expected):
    assert lcs_length(s, t) == expected


def test_long_strings():
    s = "x" + "ab" * 50 + "y"
    t = "z" + "ab" * 50 + "w"
    assert lcs_length(s, t) == 100


def test_result_is_int_when_no_match():
    result = lcs_length("a", "b")
    assert type(result) is int
    assert result == 0


def test_repeated_calls_do_not_share_state():
    assert lcs_length("abcdef", "abcdef") == 6
    assert lcs_length("ab", "ab") == 2
    assert lcs_length("a", "b") == 0


def _brute_force(s, t):
    return max(
        (
            j - i
            for i in range(len(s))
            for j in range(i + 1, len(s) + 1)
            if s[i:j] in t
        ),
        default=0,
    )


@pytest.mark.parametrize("seed", range(30))
def test_matches_brute_force_and_is_symmetric(seed):
    rng = random.Random(seed)
    s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 15)))
    t = "".join(rng.choice("abc") for _ in range(rng.randint(0, 15)))
    expected = _brute_force(s, t)
    assert lcs_length(s, t) == expected
    assert lcs_length(t, s) == expected


@pytest.mark.parametrize(
    "s, t",
    [
        (None, "abc"),
        ("abc", None),
        (123, "abc"),
        ("abc", 123),
    ],
)
def test_non_sequence_arguments_raise_type_error(s, t):
    with pytest.raises(TypeError):
        lcs_length(s, t)
