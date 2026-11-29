import itertools

import pytest

from levenshtein import levenshtein


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("", "", 0),
        ("", "a", 1),
        ("a", "", 1),
        ("", "abcdef", 6),
        ("abcdef", "", 6),
    ],
)
def test_empty_strings(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize("text", ["a", "ab", "hello", "aaaaaa", "a b\tc\n"])
def test_identical_strings_have_zero_distance(text):
    assert levenshtein(text, text) == 0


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
        ("bc", "abc"),
        ("ac", "abc"),
        ("ab", "abc"),
        ("a", "aa"),
    ],
)
def test_single_insertion(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize(
    "source, target",
    [
        ("abc", "bc"),
        ("abc", "ac"),
        ("abc", "ab"),
        ("aa", "a"),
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
        ("abc", "cba", 2),
        ("abcd", "bcda", 2),
    ],
)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("abc", "xyz", 3),
        ("abc", "vwxyz", 5),
        ("vwxyz", "abc", 5),
        ("a", "xyz", 3),
        ("xyz", "a", 3),
    ],
)
def test_no_common_characters_gives_longer_length(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("aaaa", "aa", 2),
        ("aa", "aaaaa", 3),
        ("abc", "xxabc", 2),
        ("abcxx", "abc", 2),
    ],
)
def test_length_differences(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("abc", "ABC", 3),
        ("Hello", "hello", 1),
        ("a b", "ab", 1),
        (" ", "", 1),
        ("café", "cafe", 1),
        ("123", "1234", 1),
    ],
)
def test_characters_are_compared_exactly(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "source, target",
    [
        ("kitten", "sitting"),
        ("electron", "neutron"),
        ("abc", ""),
        ("flaw", "lawn"),
    ],
)
def test_symmetry(source, target):
    assert levenshtein(source, target) == levenshtein(target, source)


def _reference_distance(source, target):
    previous = list(range(len(target) + 1))
    for i, source_char in enumerate(source, 1):
        current = [i]
        for j, target_char in enumerate(target, 1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (source_char != target_char),
                )
            )
        previous = current
    return previous[-1]


_SHORT_STRINGS = [
    "".join(chars)
    for length in range(5)
    for chars in itertools.product("abc", repeat=length)
    if length < 4 or chars[0] != "c"
]


@pytest.mark.parametrize("source", _SHORT_STRINGS)
def test_matches_reference_on_short_strings(source):
    for target in _SHORT_STRINGS:
        assert levenshtein(source, target) == _reference_distance(
            source, target
        ), (source, target)


@pytest.mark.parametrize(
    "source, target",
    [
        (None, "a"),
        ("a", None),
        (None, ""),
        ("", None),
        (1, "a"),
        ("a", 1),
    ],
)
def test_non_string_input_raises_type_error(source, target):
    with pytest.raises(TypeError):
        levenshtein(source, target)
