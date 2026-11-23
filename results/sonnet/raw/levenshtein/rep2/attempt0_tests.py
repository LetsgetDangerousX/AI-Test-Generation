import pytest

from levenshtein import levenshtein


@pytest.mark.parametrize(
    "source,target,expected",
    [
        ("", "", 0),
        ("", "a", 1),
        ("a", "", 1),
        ("", "abc", 3),
        ("abc", "", 3),
        ("a", "a", 0),
        ("a", "b", 1),
        ("abc", "abc", 0),
        ("abc", "def", 3),
        ("abc", "abcd", 1),
        ("abcd", "abc", 1),
        ("a", "ab", 1),
        ("ab", "b", 1),
        ("ab", "a", 1),
        ("b", "ab", 1),
        ("ab", "ba", 2),
        ("abc", "yabd", 2),
        ("book", "back", 2),
        ("horse", "ros", 3),
        ("flaw", "lawn", 2),
        ("kitten", "sitting", 3),
        ("saturday", "sunday", 3),
        ("electron", "neutron", 3),
        ("A", "a", 1),
        ("\u00e9", "e", 1),
        ("aaa", "aa", 1),
        ("abcabc", "abc", 3),
        ("xabc", "abcx", 2),
        ("hello", "hello", 0),
        ("hello", "jello", 1),
        ("hello", "help", 2),
    ],
)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "a,b",
    [
        ("kitten", "sitting"),
        ("flaw", "lawn"),
        ("", "abc"),
        ("horse", "ros"),
        ("abc", "yabd"),
        ("electron", "neutron"),
    ],
)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


@pytest.mark.parametrize("s", ["", "a", "abc", "hello"])
def test_identity_is_zero(s):
    assert levenshtein(s, s) == 0


def test_common_prefix_ignored():
    assert levenshtein("prefixabc", "prefixabd") == 1


def test_common_suffix_ignored():
    assert levenshtein("abcsuffix", "abdsuffix") == 1


def test_length_difference_lower_bound():
    assert levenshtein("a", "abcdef") == 5
    assert levenshtein("abcdef", "a") == 5


def test_upper_bound_max_length():
    assert levenshtein("abcd", "wxyz") == 4
    assert levenshtein("ab", "xyzw") == 4


def test_triangle_inequality_example():
    a, b, c = "kitten", "sitten", "sitting"
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


def test_non_string_raises():
    with pytest.raises(TypeError):
        levenshtein(None, "abc")
    with pytest.raises(TypeError):
        levenshtein(5, "abc")
