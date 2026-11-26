import random

import pytest

from levenshtein import levenshtein


def _reference_levenshtein(source, target):
    """Iterative Wagner-Fischer DP used as an independent oracle."""
    previous = list(range(len(target) + 1))
    for i, s_char in enumerate(source, start=1):
        current = [i]
        for j, t_char in enumerate(target, start=1):
            cost = 0 if s_char == t_char else 1
            current.append(min(
                previous[j] + 1,          # deletion
                current[j - 1] + 1,       # insertion
                previous[j - 1] + cost,   # substitution or match
            ))
        previous = current
    return previous[-1]


# ---------------------------------------------------------------------------
# Specification example and classic known distances
# ---------------------------------------------------------------------------

def test_spec_example_electron_neutron():
    assert levenshtein("electron", "neutron") == 3


@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("kitten", "sitting", 3),
        ("flaw", "lawn", 2),
        ("saturday", "sunday", 3),
        ("intention", "execution", 5),
        ("abc", "yabd", 2),
        ("ab", "ba", 2),
        ("abc", "cba", 2),
        ("kitten", "", 6),
        ("gumbo", "gambol", 2),
        ("book", "back", 2),
        ("ca", "abc", 3),
        ("bc", "abc", 1),
    ],
)
def test_known_distances(source, target, expected):
    assert levenshtein(source, target) == expected


# ---------------------------------------------------------------------------
# Empty string edge cases
# ---------------------------------------------------------------------------

def test_both_empty_returns_zero():
    assert levenshtein("", "") == 0


@pytest.mark.parametrize("target", ["a", "ab", "abc", "hello world", "x" * 12])
def test_empty_source_returns_target_length(target):
    assert levenshtein("", target) == len(target)


@pytest.mark.parametrize("source", ["a", "ab", "abc", "hello world", "x" * 12])
def test_empty_target_returns_source_length(source):
    assert levenshtein(source, "") == len(source)


# ---------------------------------------------------------------------------
# Single-character operations (boundary values for 1-edit cases)
# ---------------------------------------------------------------------------

def test_single_char_substitution():
    assert levenshtein("a", "b") == 1


def test_single_char_identical():
    assert levenshtein("a", "a") == 0


def test_single_insertion_at_end():
    assert levenshtein("abc", "abcd") == 1


def test_single_insertion_at_start():
    assert levenshtein("abc", "xabc") == 1


def test_single_insertion_in_middle():
    assert levenshtein("abc", "axbc") == 1


def test_single_deletion_at_end():
    assert levenshtein("abcd", "abc") == 1


def test_single_deletion_at_start():
    assert levenshtein("xabc", "abc") == 1


def test_single_deletion_in_middle():
    assert levenshtein("axbc", "abc") == 1


def test_single_substitution_in_middle():
    assert levenshtein("abcde", "abXde") == 1


def test_one_char_source_to_longer_target():
    # 'a' must be kept and four characters added around/after it.
    assert levenshtein("a", "abcde") == 4


def test_one_char_source_not_in_target():
    assert levenshtein("z", "abc") == 3


def test_longer_source_to_one_char_target_no_match():
    assert levenshtein("abc", "z") == 3


def test_longer_source_to_one_char_target_with_match():
    assert levenshtein("abc", "c") == 2


# ---------------------------------------------------------------------------
# Repetition and structure
# ---------------------------------------------------------------------------

def test_repeated_chars_deletion():
    assert levenshtein("aaaa", "aa") == 2


def test_repeated_chars_substitution():
    assert levenshtein("aaaa", "bbbb") == 4


def test_repeated_chars_insertion():
    assert levenshtein("aa", "aaaaa") == 3


def test_prefix_relationship():
    assert levenshtein("abc", "abcxyz") == 3


def test_suffix_relationship():
    assert levenshtein("xyzabc", "abc") == 3


def test_disjoint_strings_equal_length():
    assert levenshtein("abc", "xyz") == 3


# ---------------------------------------------------------------------------
# Case sensitivity and character classes
# ---------------------------------------------------------------------------

def test_case_sensitive_single_char():
    assert levenshtein("A", "a") == 1


def test_case_sensitive_word():
    assert levenshtein("Hello", "hello") == 1


def test_all_uppercase_vs_lowercase():
    assert levenshtein("ABC", "abc") == 3


def test_digits_and_letters():
    assert levenshtein("abc123", "abc456") == 3


def test_whitespace_is_a_character():
    assert levenshtein("a b", "ab") == 1


def test_space_vs_empty():
    assert levenshtein(" ", "") == 1


def test_punctuation_difference():
    assert levenshtein("hello!", "hello?") == 1


# ---------------------------------------------------------------------------
# Unicode
# ---------------------------------------------------------------------------

def test_unicode_accent_substitution():
    assert levenshtein("cafe", "café") == 1


def test_unicode_identical():
    assert levenshtein("héllo", "héllo") == 0


def test_unicode_vs_ascii_counts_code_points():
    assert levenshtein("héllo", "hello") == 1


def test_unicode_multi_char_difference():
    assert levenshtein("日本語", "日本") == 1


def test_unicode_emoji_single_code_point():
    assert levenshtein("😀", "😃") == 1


# ---------------------------------------------------------------------------
# Identity, symmetry, and metric properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "text",
    ["", "a", "abc", "electron", "kitten", "héllo", "aaaa", "a b c"],
)
def test_identity_returns_zero(text):
    assert levenshtein(text, text) == 0


@pytest.mark.parametrize(
    "a, b",
    [
        ("kitten", "sitting"),
        ("flaw", "lawn"),
        ("abc", "yabd"),
        ("", "xyz"),
        ("intention", "execution"),
        ("ab", "ba"),
    ],
)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


@pytest.mark.parametrize(
    "a, b, c",
    [
        ("kitten", "sitting", "sittin"),
        ("abc", "abd", "xyz"),
        ("", "ab", "abc"),
        ("flaw", "lawn", "law"),
    ],
)
def test_triangle_inequality(a, b, c):
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


@pytest.mark.parametrize(
    "a, b",
    [
        ("kitten", "sitting"),
        ("", "abcdef"),
        ("abc", "xyz"),
        ("aaaa", "a"),
        ("electron", "neutron"),
    ],
)
def test_bounded_by_length_difference_and_max_length(a, b):
    d = levenshtein(a, b)
    assert abs(len(a) - len(b)) <= d <= max(len(a), len(b))


def test_returns_integer_type():
    result = levenshtein("kitten", "sitting")
    assert isinstance(result, int)
    assert not isinstance(result, bool)


def test_distance_is_nonnegative():
    assert levenshtein("abc", "def") >= 0


# ---------------------------------------------------------------------------
# Cross-check against an independent reference on fixed-seed random inputs
# (lengths kept small: the recursion is exponential in the worst case)
# ---------------------------------------------------------------------------

def _random_string(rng, max_len, alphabet):
    length = rng.randint(0, max_len)
    return "".join(rng.choice(alphabet) for _ in range(length))


def test_matches_reference_on_seeded_random_pairs():
    rng = random.Random(20240601)
    alphabet = "abc"
    for _ in range(200):
        a = _random_string(rng, 7, alphabet)
        b = _random_string(rng, 7, alphabet)
        assert levenshtein(a, b) == _reference_levenshtein(a, b), (a, b)


def test_matches_reference_on_seeded_random_pairs_wider_alphabet():
    rng = random.Random(777)
    alphabet = "abcdefgh"
    for _ in range(100):
        a = _random_string(rng, 6, alphabet)
        b = _random_string(rng, 6, alphabet)
        assert levenshtein(a, b) == _reference_levenshtein(a, b), (a, b)


# ---------------------------------------------------------------------------
# Larger inputs
# Matching characters take the linear branch, so long identical or
# near-identical strings are cheap. Mismatches branch three ways, so any
# mismatch-heavy input is kept short.
# ---------------------------------------------------------------------------

def test_long_identical_strings():
    s = "a" * 200
    assert levenshtein(s, s) == 0


def test_long_strings_one_char_longer():
    assert levenshtein("a" * 200, "a" * 199) == 1


def test_long_common_prefix_then_substitution():
    assert levenshtein("a" * 50 + "b", "a" * 50 + "c") == 1


def test_long_common_prefix_then_two_insertions():
    assert levenshtein("a" * 100, "a" * 100 + "xy") == 2


def test_long_common_prefix_then_deletion():
    assert levenshtein("a" * 100 + "xyz", "a" * 100) == 3


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_integer_source_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(5, "abc")


def test_integer_target_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein("abc", 5)


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(None, "abc")
