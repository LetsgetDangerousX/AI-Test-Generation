import pytest
from levenshtein import levenshtein


@pytest.mark.parametrize(
    "source,target,expected",
    [
        ("", "", 0),
        ("", "abc", 3),
        ("abc", "", 3),
        ("a", "", 1),
        ("", "a", 1),
        ("abc", "abc", 0),
        ("a", "a", 0),
        ("a", "b", 1),
        ("A", "a", 1),
        ("a", "ab", 1),
        ("ab", "a", 1),
        ("ab", "b", 1),
        ("b", "ab", 1),
        ("aaa", "aa", 1),
        ("ab", "ba", 2),
        ("abc", "acb", 2),
        ("abc", "def", 3),
        ("abc", "yabd", 2),
        ("kitten", "sitting", 3),
        ("electron", "neutron", 3),
        ("flaw", "lawn", 2),
        ("book", "back", 2),
        ("horse", "ros", 3),
        ("gumbo", "gambol", 2),
        ("abcdef", "azced", 3),
        ("saturday", "sunday", 3),
        ("abc", "xyzabc", 3),
        ("abcxyz", "abc", 3),
        ("hello", "hello world"[:7], 2),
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
        ("abc", "yabd"),
        ("horse", "ros"),
        ("electron", "neutron"),
    ],
)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


@pytest.mark.parametrize("s", ["", "a", "hello", "abcabc"])
def test_identity_is_zero(s):
    assert levenshtein(s, s) == 0


def test_length_difference_lower_bound():
    assert levenshtein("a", "abcdef") == 5
    assert levenshtein("abcdef", "f") == 5


def test_triangle_inequality_example():
    a, b, c = "abc", "abd", "xbd"
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)
    assert levenshtein(a, c) == 2


def test_none_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(None, "abc")
    with pytest.raises(TypeError):
        levenshtein("abc", None)
