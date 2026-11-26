import pytest

from levenshtein import levenshtein


# ---------------------------------------------------------------------------
# Base and boundary cases
# ---------------------------------------------------------------------------

def test_both_empty_strings_distance_zero():
    assert levenshtein("", "") == 0


@pytest.mark.parametrize("target, expected", [
    ("a", 1),
    ("abc", 3),
    ("abcdefgh", 8),
])
def test_empty_source_returns_target_length(target, expected):
    assert levenshtein("", target) == expected


@pytest.mark.parametrize("source, expected", [
    ("a", 1),
    ("abc", 3),
    ("abcdefgh", 8),
])
def test_empty_target_returns_source_length(source, expected):
    assert levenshtein(source, "") == expected


@pytest.mark.parametrize("s", ["a", "abc", "hello world", "x" * 20])
def test_identical_strings_distance_zero(s):
    assert levenshtein(s, s) == 0


def test_identical_equal_content_distinct_objects_distance_zero():
    a = "".join(["mis", "sis", "sip", "pi"])
    b = "".join(["miss", "issippi"])
    assert a == "mississippi"
    assert b == "mississippi"
    assert a is not b
    assert levenshtein(a, "mississippi") == 0
    assert levenshtein(b, "mississippi") == 0


# ---------------------------------------------------------------------------
# Single-edit cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("source, target", [
    ("a", "b"),          # single substitution
    ("cat", "cut"),      # substitution in middle
    ("abc", "xbc"),      # substitution at start
    ("abc", "abx"),      # substitution at end
])
def test_single_substitution_distance_one(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize("source, target", [
    ("abc", "abcd"),     # insertion at end
    ("abc", "xabc"),     # insertion at start
    ("ac", "abc"),       # insertion in middle
    ("", "a"),           # insertion into empty
])
def test_single_insertion_distance_one(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize("source, target", [
    ("abcd", "abc"),     # deletion at end
    ("abc", "bc"),       # deletion at start
    ("cart", "cat"),     # deletion in middle
    ("a", ""),           # deletion to empty
])
def test_single_deletion_distance_one(source, target):
    assert levenshtein(source, target) == 1


# ---------------------------------------------------------------------------
# Known exact values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("source, target, expected", [
    ("kitten", "sitting", 3),
    ("saturday", "sunday", 3),
    ("flaw", "lawn", 2),
    ("electron", "neutron", 3),
    ("intention", "execution", 5),
    ("book", "back", 2),
    ("gumbo", "gambol", 2),
    ("ab", "ba", 2),          # transposition costs two edits
    ("abc", "acb", 2),        # transposition at end costs two edits
    ("abcd", "bcda", 2),      # rotation costs two edits
    ("abc", "def", 3),        # no shared characters
    ("aaaa", "aaa", 1),       # repeated characters
    ("abc", "bc", 1),
    ("ab", "", 2),
    ("", "ab", 2),
])
def test_known_exact_distances(source, target, expected):
    assert levenshtein(source, target) == expected


# ---------------------------------------------------------------------------
# Case sensitivity, whitespace, punctuation, unicode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("source, target, expected", [
    ("A", "a", 1),
    ("Abc", "abc", 1),
    ("ABC", "abc", 3),
])
def test_case_sensitive_comparison(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize("source, target, expected", [
    (" ", "", 1),
    ("a b", "ab", 1),
    ("a  b", "a b", 1),
    ("hello", "hello ", 1),
    ("\t", " ", 1),
])
def test_whitespace_counts_as_characters(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize("source, target, expected", [
    ("a.b", "a,b", 1),
    ("!?", "?!", 2),
    ("123", "12", 1),
    ("1-2", "12", 1),
])
def test_punctuation_and_digits(source, target, expected):
    assert levenshtein(source, target) == expected


@pytest.mark.parametrize("source, target, expected", [
    ("café", "cafe", 1),
    ("naïve", "naive", 1),
    ("日本", "日本語", 1),
    ("日本", "中国", 2),
    ("😀", "😃", 1),
    ("😀😀", "😀", 1),
])
def test_unicode_characters_are_single_units(source, target, expected):
    assert levenshtein(source, target) == expected


# ---------------------------------------------------------------------------
# Mathematical properties
# ---------------------------------------------------------------------------

SYMMETRY_PAIRS = [
    ("kitten", "sitting"),
    ("", "abc"),
    ("ab", "ba"),
    ("flaw", "lawn"),
    ("intention", "execution"),
    ("abcdef", "azced"),
    ("hello", "help"),
]


@pytest.mark.parametrize("a, b", SYMMETRY_PAIRS)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


TRIANGLE_TRIPLES = [
    ("kitten", "sitting", "kit"),
    ("abc", "abd", "xyz"),
    ("flaw", "lawn", "law"),
    ("", "ab", "ba"),
]


@pytest.mark.parametrize("a, b, c", TRIANGLE_TRIPLES)
def test_triangle_inequality(a, b, c):
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


BOUND_PAIRS = [
    ("kitten", "sitting"),
    ("abc", "xyz"),
    ("", "abcd"),
    ("abcd", ""),
    ("ab", "abcdef"),
    ("hello", "world"),
]


@pytest.mark.parametrize("a, b", BOUND_PAIRS)
def test_distance_bounded_by_length_difference_and_max_length(a, b):
    d = levenshtein(a, b)
    assert abs(len(a) - len(b)) <= d <= max(len(a), len(b))


@pytest.mark.parametrize("s", ["", "a", "abc", "hello", "kitten"])
def test_distance_to_self_is_zero_and_nonnegative(s):
    assert levenshtein(s, s) == 0


@pytest.mark.parametrize("a, b", [
    ("abc", "abd"),
    ("kitten", "sitting"),
    ("", "x"),
    ("ab", "ba"),
])
def test_distance_is_nonnegative_and_positive_for_distinct(a, b):
    d = levenshtein(a, b)
    assert d >= 0
    assert d > 0


@pytest.mark.parametrize("base, suffix", [
    ("abc", "d"),
    ("abc", "de"),
    ("", "xyz"),
    ("hello", "!"),
])
def test_appending_k_characters_costs_exactly_k(base, suffix):
    assert levenshtein(base, base + suffix) == len(suffix)
    assert levenshtein(base + suffix, base) == len(suffix)


@pytest.mark.parametrize("base, prefix", [
    ("abc", "x"),
    ("abc", "xy"),
    ("hello", "say "),
])
def test_prepending_k_characters_costs_exactly_k(base, prefix):
    assert levenshtein(base, prefix + base) == len(prefix)


# ---------------------------------------------------------------------------
# Longer inputs (kept small enough for the exponential recursion)
# ---------------------------------------------------------------------------

def test_long_identical_prefix_chain_is_fast_and_exact():
    a = "a" * 200
    b = "a" * 199
    assert levenshtein(a, b) == 1


def test_long_identical_strings_distance_zero():
    s = "abcdefghij" * 5
    assert levenshtein(s, s) == 0


def test_long_string_with_one_substitution():
    s = "abcdefghijklmnop"
    t = s[:8] + "Z" + s[9:]
    assert levenshtein(s, t) == 1


def test_long_string_with_one_insertion_and_deletion_mix():
    s = "abcdefghijklmnop"
    t = s[:5] + s[6:]
    assert levenshtein(s, t) == 1


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_source, good_target", [
    (5, "abc"),
    (3.14, "abc"),
])
def test_non_sequence_source_raises_type_error(bad_source, good_target):
    with pytest.raises(TypeError):
        levenshtein(bad_source, good_target)


@pytest.mark.parametrize("good_source, bad_target", [
    ("abc", 5),
    ("abc", 3.14),
])
def test_non_sequence_target_raises_type_error(good_source, bad_target):
    with pytest.raises(TypeError):
        levenshtein(good_source, bad_target)
