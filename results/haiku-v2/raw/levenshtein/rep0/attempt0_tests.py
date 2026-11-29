import pytest

from levenshtein import levenshtein


# ---------------------------------------------------------------------------
# Exact expected values for normal, edge, and boundary inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "source, target, expected",
    [
        # Empty strings
        ("", "", 0),
        ("", "a", 1),
        ("a", "", 1),
        ("", "abc", 3),
        ("abc", "", 3),
        ("ab", "", 2),
        ("", "xy", 2),
        # Single characters
        ("a", "a", 0),
        ("a", "b", 1),
        ("A", "a", 1),
        # Identical strings
        ("abc", "abc", 0),
        ("hello", "hello", 0),
        # Single substitution at start, middle, end
        ("xbc", "abc", 1),
        ("axc", "abc", 1),
        ("abx", "abc", 1),
        # Single insertion at start, middle, end
        ("bc", "abc", 1),
        ("ac", "abc", 1),
        ("abc", "abcd", 1),
        # Single deletion (reverse of insertions)
        ("abcd", "abc", 1),
        ("abc", "ac", 1),
        # Completely different, equal length
        ("abc", "xyz", 3),
        # Transposition costs 2 (no transposition operation)
        ("ab", "ba", 2),
        # Classic examples
        ("flaw", "lawn", 2),
        ("gumbo", "gambol", 2),
        ("book", "back", 2),
        ("hello", "hallo", 1),
        ("kitten", "sitting", 3),
        ("saturday", "sunday", 3),
        # Example from the specification
        ("electron", "neutron", 3),
        # Non-ASCII and whitespace are ordinary characters
        ("caf\u00e9", "cafe", 1),
        ("a b", "ab", 1),
    ],
)
def test_exact_distance(source, target, expected):
    assert levenshtein(source, target) == expected


# ---------------------------------------------------------------------------
# Length-difference behaviour
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("a", "abcdefg", 6),
        ("abcdefg", "a", 6),
        ("ab", "abcd", 2),
        ("xyz", "", 3),
        ("", "xyz", 3),
    ],
)
def test_length_difference_cost(source, target, expected):
    assert levenshtein(source, target) == expected


# ---------------------------------------------------------------------------
# Symmetry: distance must not depend on argument order
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ("kitten", "sitting"),
        ("", "abc"),
        ("flaw", "lawn"),
        ("ab", "ba"),
        ("book", "back"),
        ("electron", "neutron"),
        ("abc", "xyz"),
    ],
)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


# ---------------------------------------------------------------------------
# Identity: distance is zero only for equal strings
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s", ["", "a", "abc", "kitten", "caf\u00e9"])
def test_distance_to_self_is_zero(s):
    assert levenshtein(s, s) == 0


def test_distance_zero_only_for_equal_strings():
    assert levenshtein("abc", "abd") != 0
    assert levenshtein("abc", "ab") != 0
    assert levenshtein("", "a") != 0


# ---------------------------------------------------------------------------
# Bounds: |len(a) - len(b)| <= d <= max(len(a), len(b))
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ("kitten", "sitting"),
        ("abc", "xyz"),
        ("", "abcd"),
        ("flaw", "lawn"),
        ("ab", "ba"),
        ("saturday", "sunday"),
    ],
)
def test_distance_within_bounds(a, b):
    d = levenshtein(a, b)
    assert abs(len(a) - len(b)) <= d <= max(len(a), len(b))


# ---------------------------------------------------------------------------
# Triangle inequality: d(a, c) <= d(a, b) + d(b, c)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, c",
    [
        ("kitten", "sitting", "sit"),
        ("abc", "abd", "xbd"),
        ("", "ab", "xyz"),
        ("flaw", "lawn", "law"),
    ],
)
def test_triangle_inequality(a, b, c):
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


# ---------------------------------------------------------------------------
# Common prefix/suffix does not change the distance
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "s, t",
    [
        ("kitten", "sitting"),
        ("flaw", "lawn"),
        ("ab", "ba"),
        ("abc", "xyz"),
        ("", "abc"),
    ],
)
def test_common_prefix_ignored(s, t):
    assert levenshtein("q" + s, "q" + t) == levenshtein(s, t)


@pytest.mark.parametrize(
    "s, t",
    [
        ("kitten", "sitting"),
        ("flaw", "lawn"),
        ("ab", "ba"),
        ("abc", "xyz"),
        ("", "abc"),
    ],
)
def test_common_suffix_ignored(s, t):
    assert levenshtein(s + "q", t + "q") == levenshtein(s, t)


# ---------------------------------------------------------------------------
# Long inputs (kept linear-cost so they run quickly)
# ---------------------------------------------------------------------------

def test_long_identical_strings():
    s = "a" * 200
    assert levenshtein(s, s) == 0


def test_long_string_against_empty():
    assert levenshtein("", "a" * 200) == 200
    assert levenshtein("a" * 200, "") == 200


def test_long_string_one_char_shorter():
    assert levenshtein("a" * 200, "a" * 199) == 1


def test_long_string_single_trailing_substitution():
    assert levenshtein("a" * 200, "a" * 199 + "b") == 1


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_missing_arguments_raise_type_error():
    with pytest.raises(TypeError):
        levenshtein("abc")


def test_no_arguments_raise_type_error():
    with pytest.raises(TypeError):
        levenshtein()


@pytest.mark.parametrize(
    "source, target",
    [
        (None, "abc"),
        ("abc", None),
        (1, 2),
        ("abc", 5),
    ],
)
def test_non_string_inputs_raise_type_error(source, target):
    with pytest.raises(TypeError):
        levenshtein(source, target)
