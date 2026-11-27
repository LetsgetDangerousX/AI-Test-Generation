from itertools import combinations, product

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(candidate, text):
    remaining = iter(text)
    return all(char in remaining for char in candidate)


def brute_force_length(a, b):
    for size in range(len(a), 0, -1):
        for chars in combinations(a, size):
            if is_subsequence(chars, b):
                return size
    return 0


def all_strings(alphabet, max_length):
    return [
        "".join(chars)
        for length in range(max_length + 1)
        for chars in product(alphabet, repeat=length)
    ]


def test_docstring_example():
    assert longest_common_subsequence("headache", "pentadactyl") == "eadac"


@pytest.mark.parametrize(
    "a, b",
    [
        ("", ""),
        ("", "abc"),
        ("abc", ""),
    ],
)
def test_empty_input_returns_empty_string(a, b):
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


@pytest.mark.parametrize(
    "text",
    ["a", "ab", "abc", "aaaa", "hello world", "abcdefghij" * 5],
)
def test_identical_strings(text):
    assert longest_common_subsequence(text, text) == text


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("a", "a", "a"),
        ("a", "xyza", "a"),
        ("xyza", "a", "a"),
        ("ab", "b", "b"),
        ("b", "ab", "b"),
        ("ab", "a", "a"),
        ("a", "ab", "a"),
        ("abcde", "ace", "ace"),
        ("ace", "abcde", "ace"),
        ("abc", "xxabcxx", "abc"),
        ("xxabcxx", "abc", "abc"),
        ("axbycz", "abc", "abc"),
        ("abcdef", "abc", "abc"),
        ("abcdef", "def", "def"),
        ("axyz", "xyza", "xyz"),
        ("xyza", "axyz", "xyz"),
        ("aaaa", "aa", "aa"),
        ("aa", "aaaa", "aa"),
        ("banana", "aaa", "aaa"),
        ("abab", "bb", "bb"),
        ("AGGTAB", "GXTXAYB", "GTAB"),
        ("XMJYAUZ", "MZJAWXU", "MJAU"),
        ("a b c", "  ", "  "),
        ("a1!b2?", "1!2?", "1!2?"),
        ("héllo wörld", "éö", "éö"),
        ("aBcD", "BD", "BD"),
    ],
)
def test_unique_answer(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


@pytest.mark.parametrize(
    "a, b, valid_answers",
    [
        ("ab", "ba", {"a", "b"}),
        ("abc", "cba", {"a", "b", "c"}),
        ("abcxyz", "xyzabc", {"abc", "xyz"}),
        ("ABCBDAB", "BDCABA", {"BCBA", "BCAB", "BDAB"}),
    ],
)
def test_ties_return_any_longest_answer(a, b, valid_answers):
    assert longest_common_subsequence(a, b) in valid_answers


def test_result_is_string():
    assert isinstance(longest_common_subsequence("abc", "abd"), str)


@pytest.mark.parametrize("a", all_strings("ab", 4))
def test_exhaustive_binary_strings(a):
    for b in all_strings("ab", 4):
        result = longest_common_subsequence(a, b)
        assert is_subsequence(result, a), (a, b, result)
        assert is_subsequence(result, b), (a, b, result)
        assert len(result) == brute_force_length(a, b), (a, b, result)


@pytest.mark.parametrize("a", all_strings("abc", 3))
def test_exhaustive_ternary_strings(a):
    for b in all_strings("abc", 3):
        result = longest_common_subsequence(a, b)
        assert is_subsequence(result, a), (a, b, result)
        assert is_subsequence(result, b), (a, b, result)
        assert len(result) == brute_force_length(a, b), (a, b, result)
