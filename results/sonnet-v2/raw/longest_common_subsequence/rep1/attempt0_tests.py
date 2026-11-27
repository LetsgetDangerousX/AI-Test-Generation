import itertools
import random

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(candidate, text):
    remaining = iter(text)
    return all(char in remaining for char in candidate)


def brute_force_length(a, b):
    for size in range(min(len(a), len(b)), 0, -1):
        for combo in itertools.combinations(a, size):
            if is_subsequence(combo, b):
                return size
    return 0


def test_documented_example():
    assert longest_common_subsequence("headache", "pentadactyl") == "eadac"


@pytest.mark.parametrize(
    "a, b",
    [
        ("", ""),
        ("", "a"),
        ("a", ""),
        ("", "abcdef"),
        ("abcdef", ""),
    ],
)
def test_empty_input_gives_empty_string(a, b):
    assert longest_common_subsequence(a, b) == ""


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("a", "a", "a"),
        ("a", "b", ""),
        ("a", "xyza", "a"),
        ("xyza", "a", "a"),
        ("a", "axyz", "a"),
        ("axyz", "a", "a"),
        ("a", "xay", "a"),
        ("xay", "a", "a"),
    ],
)
def test_single_character(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize("text", ["ab", "abc", "hello", "aaaaa", "racecar"])
def test_identical_strings_return_whole_string(text):
    assert longest_common_subsequence(text, text) == text


@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "xyz"),
        ("aaaa", "bbbb"),
        ("abcdefg", "hijklmn"),
    ],
)
def test_no_common_characters(a, b):
    assert longest_common_subsequence(a, b) == ""


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("abcde", "ace", "ace"),
        ("ace", "abcde", "ace"),
        ("abc", "ac", "ac"),
        ("ac", "abc", "ac"),
        ("abc", "xabc", "abc"),
        ("xabc", "abc", "abc"),
        ("abc", "abcx", "abc"),
        ("abcx", "abc", "abc"),
        ("a1b2c3", "abc", "abc"),
        ("abc", "z-a-z-b-z-c", "abc"),
    ],
)
def test_one_string_is_subsequence_of_other(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("xabc", "abcx", "abc"),
        ("abcx", "xabc", "abc"),
        ("abcd", "dabc", "abc"),
        ("dabc", "abcd", "abc"),
        ("AGGTAB", "GXTXAYB", "GTAB"),
        ("XMJYAUZ", "MZJAWXU", "MJAU"),
        ("abcdxyz", "xyzabcd", "abcd"),
    ],
)
def test_unique_longest_answer(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("aaaa", "aa", "aa"),
        ("aa", "aaaa", "aa"),
        ("aabb", "ab", "ab"),
        ("banana", "aaa", "aaa"),
        ("mississippi", "ssss", "ssss"),
        ("aab", "abb", "ab"),
    ],
)
def test_repeated_characters_respect_counts(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a, b, valid",
    [
        ("ab", "ba", {"a", "b"}),
        ("abab", "baba", {"aba", "bab"}),
        ("ABCBDAB", "BDCABA", {"BCBA", "BCAB", "BDAB"}),
    ],
)
def test_ties_return_any_longest_answer(a, b, valid):
    assert longest_common_subsequence(a, b) in valid


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("ABC", "abc", ""),
        ("aBc", "abc", "ac"),
        ("a b c", "abc", "abc"),
        ("a b", "x y", " "),
        ("héllo", "hél", "hél"),
        ("12345", "135", "135"),
        ("a\nb", "\n", "\n"),
    ],
)
def test_case_whitespace_and_unicode(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


def test_all_short_binary_strings_match_brute_force():
    words = [
        "".join(letters)
        for size in range(5)
        for letters in itertools.product("ab", repeat=size)
    ]
    for a in words:
        for b in words:
            result = longest_common_subsequence(a, b)
            assert isinstance(result, str)
            assert is_subsequence(result, a), (a, b, result)
            assert is_subsequence(result, b), (a, b, result)
            assert len(result) == brute_force_length(a, b), (a, b, result)


@pytest.mark.parametrize("seed", range(20))
def test_seeded_random_strings_match_brute_force(seed):
    rng = random.Random(seed)
    a = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 8)))
    b = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 8)))

    result = longest_common_subsequence(a, b)

    assert is_subsequence(result, a)
    assert is_subsequence(result, b)
    assert len(result) == brute_force_length(a, b)


def test_non_sequence_arguments_raise_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence(123, 456)
