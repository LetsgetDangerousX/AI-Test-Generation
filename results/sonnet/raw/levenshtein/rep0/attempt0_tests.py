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
        ("abc", "abc", 0),
        ("a", "a", 0),
        ("a", "b", 1),
        ("a", "ab", 1),
        ("ab", "a", 1),
        ("a", "ba", 1),
        ("ba", "a", 1),
        ("abc", "axc", 1),
        ("abc", "ac", 1),
        ("ac", "abc", 1),
        ("abc", "xabc", 1),
        ("abcx", "abc", 1),
        ("abc", "abcx", 1),
        ("xabc", "abc", 1),
        ("ab", "ba", 2),
        ("abc", "cba", 2),
        ("abc", "def", 3),
        ("a", "aaaa", 3),
        ("aaaa", "a", 3),
        ("flaw", "lawn", 2),
        ("gumbo", "gambol", 2),
        ("book", "back", 2),
        ("kitten", "sitting", 3),
        ("saturday", "sunday", 3),
        ("electron", "neutron", 3),
    ],
)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize(
    "a,b",
    [
        ("kitten", "sitting"),
        ("flaw", "lawn"),
        ("abc", "cba"),
        ("", "abc"),
        ("book", "back"),
        ("saturday", "sunday"),
    ],
)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


def test_case_sensitive():
    assert levenshtein("a", "A") == 1
    assert levenshtein("abc", "ABC") == 3


def test_whitespace_counts():
    assert levenshtein("a b", "ab") == 1
    assert levenshtein(" ", "") == 1


def test_identical_long_strings():
    s = "x" * 200
    assert levenshtein(s, s) == 0


def test_common_prefix_and_suffix():
    assert levenshtein("prefixAend", "prefixBend") == 1


def test_length_difference_lower_bound():
    assert levenshtein("abcdef", "abc") == 3
    assert levenshtein("abc", "abcdef") == 3


def test_triangle_inequality_example():
    a, b, c = "abc", "abd", "xbd"
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


def test_none_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(None, "abc")
    with pytest.raises(TypeError):
        levenshtein("abc", None)
