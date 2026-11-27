import itertools

import pytest

from levenshtein import levenshtein


def reference_distance(source, target):
    previous = list(range(len(target) + 1))
    for i, s_char in enumerate(source, start=1):
        current = [i]
        for j, t_char in enumerate(target, start=1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (s_char != t_char),
                )
            )
        previous = current
    return previous[-1]


SMALL_STRINGS = [
    "".join(chars)
    for length in range(5)
    for chars in itertools.product("abc", repeat=length)
    if length < 4 or set(chars) <= {"a", "b"}
]


def test_both_empty():
    assert levenshtein("", "") == 0


@pytest.mark.parametrize(
    "word, expected",
    [("a", 1), ("ab", 2), ("hello", 5), ("   ", 3), ("a" * 1000, 1000)],
)
def test_empty_source(word, expected):
    assert levenshtein("", word) == expected


@pytest.mark.parametrize(
    "word, expected",
    [("a", 1), ("ab", 2), ("hello", 5), ("   ", 3), ("a" * 1000, 1000)],
)
def test_empty_target(word, expected):
    assert levenshtein(word, "") == expected


@pytest.mark.parametrize("word", ["a", "ab", "electron", "a b c", "z" * 100])
def test_identical_strings(word):
    assert levenshtein(word, word) == 0


@pytest.mark.parametrize(
    "source, target",
    [
        ("a", "b"),
        ("abc", "xbc"),
        ("abc", "axc"),
        ("abc", "abx"),
    ],
)
def test_single_substitution(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize(
    "source, target",
    [
        ("abc", "xabc"),
        ("abc", "axbc"),
        ("abc", "abxc"),
        ("abc", "abcx"),
    ],
)
def test_single_insertion(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize(
    "source, target",
    [
        ("xabc", "abc"),
        ("axbc", "abc"),
        ("abxc", "abc"),
        ("abcx", "abc"),
    ],
)
def test_single_deletion(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("electron", "neutron", 3),
        ("kitten", "sitting", 3),
        ("saturday", "sunday", 3),
        ("flaw", "lawn", 2),
        ("gumbo", "gambol", 2),
        ("book", "back", 2),
        ("abcdef", "azced", 3),
        ("ab", "ba", 2),
        ("abc", "xyz", 3),
        ("abc", "vwxyz", 5),
        ("vwxyz", "abc", 5),
        ("a", "aaaa", 3),
        ("aaaa", "a", 3),
        ("abcde", "bcdef", 2),
        ("abc", "cba", 2),
    ],
)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


def test_comparison_is_case_sensitive():
    assert levenshtein("abc", "ABC") == 3


def test_whitespace_counts_as_character():
    assert levenshtein("ab", "a b") == 1


def test_unicode_characters():
    assert levenshtein("café", "cafe") == 1


def test_matches_reference_on_all_small_pairs():
    mismatches = [
        (source, target)
        for source in SMALL_STRINGS
        for target in SMALL_STRINGS
        if levenshtein(source, target) != reference_distance(source, target)
    ]
    assert mismatches == []


@pytest.mark.parametrize(
    "source, target",
    [
        (None, "a"),
        ("a", None),
        (None, ""),
        ("", None),
        (5, "a"),
        ("a", 5),
    ],
)
def test_non_string_input_raises_type_error(source, target):
    with pytest.raises(TypeError):
        levenshtein(source, target)
