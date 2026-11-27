import pytest

from levenshtein import levenshtein


# Empty-string boundaries
@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("", "", 0),
        ("", "a", 1),
        ("a", "", 1),
        ("", "abc", 3),
        ("abc", "", 3),
        ("", "x" * 5, 5),
        ("y" * 5, "", 5),
    ],
)
def test_empty_string_boundaries(source, target, expected):
    assert levenshtein(source, target) == expected


# Single-character cases
@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("a", "a", 0),
        ("a", "b", 1),
        ("a", "ab", 1),
        ("ab", "a", 1),
        ("a", "ba", 1),
        ("ba", "a", 1),
    ],
)
def test_single_character_cases(source, target, expected):
    assert levenshtein(source, target) == expected


# Identical strings have distance zero
@pytest.mark.parametrize("word", ["a", "abc", "hello", "aaaa", "x y z"])
def test_identical_strings_have_zero_distance(word):
    assert levenshtein(word, word) == 0


# Single substitution
@pytest.mark.parametrize(
    "source, target",
    [
        ("abc", "abd"),
        ("abc", "xbc"),
        ("abc", "axc"),
        ("cat", "cut"),
    ],
)
def test_single_substitution_is_one(source, target):
    assert levenshtein(source, target) == 1


# Single insertion
@pytest.mark.parametrize(
    "source, target",
    [
        ("ab", "abc"),
        ("ab", "xab"),
        ("ab", "axb"),
        ("abc", "abbc"),
    ],
)
def test_single_insertion_is_one(source, target):
    assert levenshtein(source, target) == 1


# Single deletion
@pytest.mark.parametrize(
    "source, target",
    [
        ("abc", "ab"),
        ("abc", "bc"),
        ("abc", "ac"),
        ("abbc", "abc"),
    ],
)
def test_single_deletion_is_one(source, target):
    assert levenshtein(source, target) == 1


# Multi-edit cases with exact expected values
@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("abc", "xyz", 3),
        ("abcde", "vwxyz", 5),
        ("abc", "cba", 2),
        ("ab", "ba", 2),
        ("abc", "abcdef", 3),
        ("abcdef", "abc", 3),
        ("abcdef", "abcxyz", 3),
        ("abcxyz", "abcdef", 3),
        ("aaa", "aaaa", 1),
        ("aaaa", "", 4),
        ("abc", "xbz", 2),
    ],
)
def test_multi_edit_exact_values(source, target, expected):
    assert levenshtein(source, target) == expected


# Case sensitivity and whitespace are significant characters
@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("A", "a", 1),
        ("Abc", "abc", 1),
        ("a b", "ab", 1),
        ("ab", " ab", 1),
        ("a\tb", "a b", 1),
    ],
)
def test_case_and_whitespace_are_significant(source, target, expected):
    assert levenshtein(source, target) == expected


# Unicode characters are counted as single characters
@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("é", "e", 1),
        ("日本", "日", 1),
        ("日本", "中国", 2),
        ("naïve", "naive", 1),
        ("😀", "😃", 1),
        ("😀😀", "😀", 1),
    ],
)
def test_unicode_characters(source, target, expected):
    assert levenshtein(source, target) == expected


# Symmetry: distance(a, b) == distance(b, a)
@pytest.mark.parametrize(
    "source, target",
    [
        ("", "abc"),
        ("abc", "xyz"),
        ("abc", "cba"),
        ("abcdef", "abcxyz"),
        ("ab", "abc"),
        ("kitten", "sittin"),
    ],
)
def test_symmetry(source, target):
    assert levenshtein(source, target) == levenshtein(target, source)


# Identity of indiscernibles: zero only when strings are equal
@pytest.mark.parametrize(
    "source, target",
    [
        ("a", "b"),
        ("abc", "abd"),
        ("", "a"),
        ("ab", "ba"),
    ],
)
def test_nonzero_for_different_strings(source, target):
    assert levenshtein(source, target) > 0


# Bounds: |len(a) - len(b)| <= d(a, b) <= max(len(a), len(b))
@pytest.mark.parametrize(
    "source, target",
    [
        ("", ""),
        ("abc", "xyz"),
        ("abc", "cba"),
        ("abcdef", "abc"),
        ("a", "abcde"),
        ("abcde", "vwxyz"),
    ],
)
def test_distance_within_length_bounds(source, target):
    d = levenshtein(source, target)
    assert abs(len(source) - len(target)) <= d
    assert d <= max(len(source), len(target))


# Triangle inequality: d(a, c) <= d(a, b) + d(b, c)
@pytest.mark.parametrize(
    "a, b, c",
    [
        ("abc", "abd", "xyz"),
        ("", "ab", "ba"),
        ("abc", "cba", "abcd"),
        ("a", "b", "c"),
        ("ab", "a", "xyz"),
    ],
)
def test_triangle_inequality(a, b, c):
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


# Result is an int
@pytest.mark.parametrize(
    "source, target",
    [("", ""), ("abc", "abd"), ("abc", "xyz")],
)
def test_return_type_is_int(source, target):
    result = levenshtein(source, target)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# Error conditions: non-string inputs raise TypeError
@pytest.mark.parametrize(
    "source, target",
    [
        (5, "abc"),
        ("abc", 5),
        (5, 7),
        (None, "abc"),
        ("abc", None),
    ],
)
def test_non_string_inputs_raise_type_error(source, target):
    with pytest.raises(TypeError):
        levenshtein(source, target)
