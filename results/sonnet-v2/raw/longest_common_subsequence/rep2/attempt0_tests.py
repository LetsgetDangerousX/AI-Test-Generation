from itertools import combinations, product

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(sub, text):
    remaining = iter(text)
    return all(char in remaining for char in sub)


def all_common_longest(a, b):
    """Brute-force oracle: the set of all longest common subsequences."""
    for size in range(min(len(a), len(b)), -1, -1):
        found = {
            "".join(chars)
            for chars in combinations(a, size)
            if is_subsequence(chars, b)
        }
        if found:
            return found
    return {""}


def all_strings(alphabet, max_length):
    return [
        "".join(chars)
        for size in range(max_length + 1)
        for chars in product(alphabet, repeat=size)
    ]


def test_spec_example():
    assert longest_common_subsequence("headache", "pentadactyl") == "eadac"


def test_spec_example_swapped():
    assert longest_common_subsequence("pentadactyl", "headache") == "eadac"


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
    "a, b",
    [
        ("a", "b"),
        ("abc", "xyz"),
        ("aaaa", "bbbb"),
        ("abc", "ABC"),
    ],
)
def test_no_common_characters(a, b):
    assert longest_common_subsequence(a, b) == ""


@pytest.mark.parametrize("text", ["a", "ab", "abc", "aaaaa", "hello world"])
def test_identical_strings(text):
    assert longest_common_subsequence(text, text) == text


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("a", "a", "a"),
        ("a", "xyza", "a"),
        ("xyza", "a", "a"),
        ("abcde", "ace", "ace"),
        ("ace", "abcde", "ace"),
        ("xabc", "abc", "abc"),
        ("abc", "xabc", "abc"),
        ("abcx", "abc", "abc"),
        ("abc", "abcx", "abc"),
        ("axbycz", "abc", "abc"),
        ("abc", "axbycz", "abc"),
        ("xaybzc", "paqbrc", "abc"),
        ("abcd", "dabc", "abc"),
        ("dabc", "abcd", "abc"),
        ("zabc", "abcz", "abc"),
        ("XMJYAUZ", "MZJAWXU", "MJAU"),
    ],
)
def test_unique_answer(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("aaaa", "aa", "aa"),
        ("aa", "aaaa", "aa"),
        ("banana", "aaa", "aaa"),
        ("aabb", "abab", None),
        ("abba", "aa", "aa"),
        ("a", "aaa", "a"),
    ],
)
def test_repeated_characters(a, b, expected):
    result = longest_common_subsequence(a, b)
    if expected is None:
        assert result in {"aab", "abb"}
    else:
        assert result == expected


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("a b c", "abc", "abc"),
        ("a b", "x y", " "),
        ("1a2b3", "123", "123"),
        ("!@#$", "@$", "@$"),
        ("line\none", "\n", "\n"),
        ("héllo", "hél", "hél"),
        ("AbC", "abc", "b"),
    ],
)
def test_special_characters_and_case(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a, b, valid",
    [
        ("ab", "ba", {"a", "b"}),
        ("abc", "cba", {"a", "b", "c"}),
        ("abcbdab", "bdcaba", {"bcba", "bcab", "bdab"}),
    ],
)
def test_ties_accept_any_longest(a, b, valid):
    assert longest_common_subsequence(a, b) in valid


def test_returns_str_type():
    assert isinstance(longest_common_subsequence("abc", "abd"), str)


@pytest.mark.parametrize("alphabet, max_length", [("ab", 4), ("abc", 3)])
def test_matches_brute_force_on_small_inputs(alphabet, max_length):
    strings = all_strings(alphabet, max_length)
    for a in strings:
        for b in strings:
            result = longest_common_subsequence(a, b)
            assert result in all_common_longest(a, b), (a, b, result)
