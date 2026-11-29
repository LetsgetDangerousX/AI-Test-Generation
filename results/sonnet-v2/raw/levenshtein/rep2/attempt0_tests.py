import itertools
from functools import lru_cache

import pytest

from levenshtein import levenshtein


def reference_distance(source, target):
    @lru_cache(maxsize=None)
    def dist(i, j):
        if i == 0:
            return j
        if j == 0:
            return i
        cost = 0 if source[i - 1] == target[j - 1] else 1
        return min(
            dist(i - 1, j) + 1,
            dist(i, j - 1) + 1,
            dist(i - 1, j - 1) + cost,
        )

    return dist(len(source), len(target))


SHORT_STRINGS = [
    "".join(chars)
    for length in range(5)
    for chars in itertools.product("abc", repeat=length)
]


def test_specification_example():
    assert levenshtein("electron", "neutron") == 3


def test_both_empty():
    assert levenshtein("", "") == 0


@pytest.mark.parametrize("text", ["a", "ab", "hello", "a" * 50])
def test_empty_source_returns_target_length(text):
    assert levenshtein("", text) == len(text)


@pytest.mark.parametrize("text", ["a", "ab", "hello", "a" * 50])
def test_empty_target_returns_source_length(text):
    assert levenshtein(text, "") == len(text)


@pytest.mark.parametrize("text", ["a", "ab", "abc", "electron", "a" * 200])
def test_identical_strings_have_zero_distance(text):
    assert levenshtein(text, text) == 0


@pytest.mark.parametrize(
    "source, target, expected",
    [
        # single substitution
        ("a", "b", 1),
        ("cat", "bat", 1),
        ("cat", "cut", 1),
        ("cat", "car", 1),
        # single insertion
        ("at", "cat", 1),
        ("ct", "cat", 1),
        ("ca", "cat", 1),
        # single deletion
        ("cat", "at", 1),
        ("cat", "ct", 1),
        ("cat", "ca", 1),
        # repeated characters
        ("aaa", "aa", 1),
        ("aa", "aaaa", 2),
        ("a", "aaaaa", 4),
        # nothing in common
        ("abc", "xyz", 3),
        ("a", "xyz", 3),
        ("xyz", "a", 3),
        ("abcdefg", "tuvwxyz", 7),
        # one shared character
        ("a", "xya", 2),
        ("xya", "a", 2),
        # transpositions count as two edits
        ("ab", "ba", 2),
        ("abc", "cba", 2),
        # shifted content
        ("abcd", "bcda", 2),
        ("flaw", "lawn", 2),
        # classic examples
        ("kitten", "sitting", 3),
        ("sitting", "kitten", 3),
        ("saturday", "sunday", 3),
        ("gumbo", "gambol", 2),
        ("book", "back", 2),
        ("abcdef", "azced", 3),
        ("neutron", "electron", 3),
    ],
)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("A", "a", 1),
        ("ABC", "abc", 3),
        (" ", "", 1),
        ("a b", "ab", 1),
        ("a\n", "a\t", 1),
        ("café", "cafe", 1),
        ("日本語", "日本", 1),
        ("😀a", "😃a", 1),
    ],
)
def test_case_whitespace_and_unicode(source, target, expected):
    assert levenshtein(source, target) == expected


def test_long_common_prefix_with_one_difference():
    assert levenshtein("a" * 100 + "b", "a" * 100 + "c") == 1


@pytest.mark.parametrize("source", SHORT_STRINGS[:40])
def test_matches_reference_on_all_short_strings(source):
    for target in SHORT_STRINGS:
        assert levenshtein(source, target) == reference_distance(source, target), (
            source,
            target,
        )


@pytest.mark.parametrize(
    "source, target",
    [
        (None, "a"),
        ("a", None),
        (None, ""),
        ("", None),
        (1, 2),
        (123, "abc"),
    ],
)
def test_non_string_input_raises_type_error(source, target):
    with pytest.raises(TypeError):
        levenshtein(source, target)


@pytest.mark.parametrize("args", [(), ("a",), ("a", "b", "c")])
def test_wrong_argument_count_raises_type_error(args):
    with pytest.raises(TypeError):
        levenshtein(*args)
