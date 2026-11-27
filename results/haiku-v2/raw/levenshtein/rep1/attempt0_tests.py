import pytest

from levenshtein import levenshtein


# ---------------------------------------------------------------------------
# Known exact distances (normal cases, edge cases, classic examples)
# ---------------------------------------------------------------------------

KNOWN_DISTANCES = [
    ("", "", 0),
    ("", "a", 1),
    ("a", "", 1),
    ("", "abc", 3),
    ("abc", "", 3),
    ("a", "a", 0),
    ("a", "b", 1),
    ("ab", "ba", 2),
    ("abc", "abd", 1),
    ("abc", "bc", 1),
    ("abc", "ab", 1),
    ("abc", "xabc", 1),
    ("abc", "axbc", 1),
    ("abc", "xyz", 3),
    ("abc", "cba", 2),
    ("kitten", "sitting", 3),
    ("kitten", "kitten", 0),
    ("flaw", "lawn", 2),
    ("electron", "neutron", 3),
    ("saturday", "sunday", 3),
    ("book", "back", 2),
    ("gumbo", "gambol", 2),
    ("aaaa", "aa", 2),
    ("aa", "aaaa", 2),
    ("ab", "abcd", 2),
    ("abcdef", "abcdef", 0),
    ("Hello", "hello", 1),
    ("caf\u00e9", "cafe", 1),
]


@pytest.mark.parametrize("source, target, expected", KNOWN_DISTANCES)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


def test_spec_example_electron_neutron():
    assert levenshtein("electron", "neutron") == 3


def test_result_is_int_not_bool():
    result = levenshtein("abc", "abd")
    assert isinstance(result, int)
    assert not isinstance(result, bool)
    assert result == 1


# ---------------------------------------------------------------------------
# Empty string boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("length", [1, 2, 3, 5, 8])
def test_empty_source_equals_target_length(length):
    assert levenshtein("", "x" * length) == length


@pytest.mark.parametrize("length", [1, 2, 3, 5, 8])
def test_empty_target_equals_source_length(length):
    assert levenshtein("x" * length, "") == length


def test_both_empty_is_zero():
    assert levenshtein("", "") == 0


# ---------------------------------------------------------------------------
# Identity: distance of a string with itself is zero
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s", ["a", "ab", "hello", "x" * 8, "Mixed Case 123"])
def test_identity_is_zero(s):
    assert levenshtein(s, s) == 0


# ---------------------------------------------------------------------------
# Single-character operations each cost exactly one
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("ch", list("abcxyz0 9"))
def test_single_char_substitution_costs_one(ch):
    other = "q" if ch != "q" else "r"
    assert levenshtein(ch, other) == 1


@pytest.mark.parametrize("pos", range(6))
def test_single_insertion_at_each_position_costs_one(pos):
    base = "hello"
    inserted = base[:pos] + "X" + base[pos:]
    assert levenshtein(base, inserted) == 1
    assert levenshtein(inserted, base) == 1


@pytest.mark.parametrize("pos", range(5))
def test_single_deletion_at_each_position_costs_one(pos):
    base = "hello"
    deleted = base[:pos] + base[pos + 1:]
    assert levenshtein(base, deleted) == 1
    assert levenshtein(deleted, base) == 1


@pytest.mark.parametrize("pos", range(4))
def test_single_substitution_at_each_position_costs_one(pos):
    base = "abcd"
    substituted = base[:pos] + "Z" + base[pos + 1:]
    assert levenshtein(base, substituted) == 1


def test_substitution_is_not_cost_two():
    # A faulty implementation that charges 2 for substitution would fail here.
    assert levenshtein("a", "b") == 1
    assert levenshtein("cat", "cot") == 1


def test_case_sensitive():
    assert levenshtein("A", "a") == 1
    assert levenshtein("ABC", "abc") == 3


# ---------------------------------------------------------------------------
# Length-based boundary behavior
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 7])
def test_single_char_vs_longer_string(n):
    # Keep the matching char, delete the rest.
    assert levenshtein("b", "a" * n + "b" + "a" * 0) == n
    assert levenshtein("a" * n + "b", "b") == n


def test_prefix_extension_cost_equals_extra_length():
    assert levenshtein("abc", "abcdefg") == 4
    assert levenshtein("abcdefg", "abc") == 4


def test_suffix_extension_cost_equals_extra_length():
    assert levenshtein("xyz", "abcxyz") == 3
    assert levenshtein("abcxyz", "xyz") == 3


# ---------------------------------------------------------------------------
# Symmetry
# ---------------------------------------------------------------------------

SYMMETRY_PAIRS = [
    ("", "abc"),
    ("a", "b"),
    ("kitten", "sitting"),
    ("flaw", "lawn"),
    ("electron", "neutron"),
    ("ab", "ba"),
    ("abc", "xyz"),
    ("book", "back"),
    ("abcdef", "azced"),
]


@pytest.mark.parametrize("a, b", SYMMETRY_PAIRS)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


# ---------------------------------------------------------------------------
# Metric bounds: |len(a) - len(b)| <= d(a, b) <= max(len(a), len(b))
# ---------------------------------------------------------------------------

BOUND_PAIRS = [
    ("", ""),
    ("", "abcd"),
    ("abc", "abc"),
    ("abc", "xyz"),
    ("kitten", "sitting"),
    ("ab", "abcdefgh"),
    ("saturday", "sunday"),
]


@pytest.mark.parametrize("a, b", BOUND_PAIRS)
def test_distance_within_length_bounds(a, b):
    d = levenshtein(a, b)
    assert abs(len(a) - len(b)) <= d
    assert d <= max(len(a), len(b))


# ---------------------------------------------------------------------------
# Triangle inequality: d(a, c) <= d(a, b) + d(b, c)
# ---------------------------------------------------------------------------

TRIPLES = [
    ("kitten", "sitting", "sittin"),
    ("abc", "xbz", "xyz"),
    ("", "ab", "ba"),
    ("flaw", "lawn", "law"),
    ("abcd", "abd", "bd"),
]


@pytest.mark.parametrize("a, b, c", TRIPLES)
def test_triangle_inequality(a, b, c):
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


# ---------------------------------------------------------------------------
# Error conditions: non-string inputs are not valid
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "source, target",
    [
        (None, "a"),
        ("a", None),
        (None, None),
        ("", None),
        (None, ""),
    ],
)
def test_none_input_raises_type_error(source, target):
    with pytest.raises(TypeError):
        levenshtein(source, target)


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(1, "a")
