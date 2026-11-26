import pytest

from levenshtein import levenshtein


# --- Spec example and well-known reference pairs ---

@pytest.mark.parametrize(
    "source, target, expected",
    [
        ("electron", "neutron", 3),
        ("kitten", "sitting", 3),
        ("sunday", "saturday", 3),
        ("flaw", "lawn", 2),
        ("book", "back", 2),
        ("gumbo", "gambol", 2),
    ],
)
def test_known_reference_distances(source, target, expected):
    assert levenshtein(source, target) == expected


# --- Empty string edge cases ---

def test_both_empty_strings_is_zero():
    assert levenshtein("", "") == 0


@pytest.mark.parametrize("target, expected", [("a", 1), ("abc", 3), ("abcdef", 6)])
def test_empty_source_returns_target_length(target, expected):
    assert levenshtein("", target) == expected


@pytest.mark.parametrize("source, expected", [("a", 1), ("abc", 3), ("abcdef", 6)])
def test_empty_target_returns_source_length(source, expected):
    assert levenshtein(source, "") == expected


# --- Identical strings ---

@pytest.mark.parametrize("s", ["a", "abc", "hello world", "aaaa", "x" * 10])
def test_identical_strings_have_zero_distance(s):
    assert levenshtein(s, s) == 0


# --- Single-edit operations ---

@pytest.mark.parametrize(
    "source, target",
    [
        ("a", "b"),        # substitution of a single char
        ("abc", "axc"),    # substitution in middle
        ("abc", "xbc"),    # substitution at start
        ("abc", "abx"),    # substitution at end
    ],
)
def test_single_substitution_is_one(source, target):
    assert levenshtein(source, target) == 1


@pytest.mark.parametrize(
    "source, target",
    [
        ("ab", "abc"),     # insertion at end
        ("ab", "xab"),     # insertion at start
        ("ab", "axb"),     # insertion in middle
    ],
)
def test_single_insertion_is_one(source, target):
    assert levenshtein(source, target) == 1
    assert levenshtein(target, source) == 1


def test_single_character_inserted_into_empty():
    assert levenshtein("", "x") == 1
    assert levenshtein("x", "") == 1


# --- Completely different strings ---

def test_completely_different_same_length_equals_length():
    assert levenshtein("abc", "xyz") == 3


def test_completely_different_different_length():
    # "ab" -> "xyz": substitute both, insert one = 3
    assert levenshtein("ab", "xyz") == 3


def test_disjoint_single_chars():
    assert levenshtein("a", "z") == 1


# --- Prefix / suffix behaviour ---

def test_common_prefix_does_not_change_distance():
    assert levenshtein("prefixx", "prefixy") == 1
    assert levenshtein("prefixabc", "prefixaxc") == 1


def test_common_suffix_does_not_change_distance():
    assert levenshtein("xabc", "yabc") == 1
    assert levenshtein("abcx", "abcy") == 1


def test_leading_extra_char_is_one():
    assert levenshtein("xabc", "abc") == 1


def test_trailing_extra_char_is_one():
    assert levenshtein("abcx", "abc") == 1


# --- Transposition is NOT a single edit in plain Levenshtein ---

def test_adjacent_transposition_costs_two():
    assert levenshtein("ab", "ba") == 2


def test_transposition_in_longer_word_costs_two():
    assert levenshtein("abcd", "abdc") == 2


# --- Case sensitivity and character handling ---

def test_case_difference_is_one_edit():
    assert levenshtein("A", "a") == 1


def test_case_sensitive_full_word():
    assert levenshtein("Hello", "hello") == 1


def test_space_is_a_character():
    assert levenshtein("a b", "ab") == 1


def test_digits_and_symbols_are_compared_literally():
    assert levenshtein("123", "12!") == 1


def test_unicode_accented_character_is_one_edit():
    assert levenshtein("café", "cafe") == 1


def test_unicode_single_code_point_vs_empty():
    assert levenshtein("é", "") == 1
    assert levenshtein("", "é") == 1


# --- Symmetry ---

@pytest.mark.parametrize(
    "a, b",
    [
        ("kitten", "sitting"),
        ("sunday", "saturday"),
        ("abc", ""),
        ("", "xyz"),
        ("ab", "ba"),
        ("flaw", "lawn"),
        ("electron", "neutron"),
    ],
)
def test_symmetry(a, b):
    assert levenshtein(a, b) == levenshtein(b, a)


# --- Bounds ---

@pytest.mark.parametrize(
    "a, b",
    [
        ("kitten", "sitting"),
        ("abc", "xyzw"),
        ("a", "bbbbb"),
        ("hello", "he"),
        ("", "abcd"),
    ],
)
def test_distance_within_length_bounds(a, b):
    d = levenshtein(a, b)
    assert d >= abs(len(a) - len(b))
    assert d <= max(len(a), len(b))


def test_distance_at_most_longer_length_when_disjoint():
    assert levenshtein("aaa", "bbbbb") == 5


def test_distance_equals_length_difference_for_subsequence():
    # "ace" is a subsequence of "abcde": only 2 insertions needed
    assert levenshtein("ace", "abcde") == 2


# --- Triangle inequality ---

@pytest.mark.parametrize(
    "a, b, c",
    [
        ("kitten", "sitting", "sittin"),
        ("abc", "abd", "xbd"),
        ("", "ab", "ba"),
        ("flaw", "lawn", "law"),
    ],
)
def test_triangle_inequality(a, b, c):
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


# --- Return type ---

def test_returns_int():
    result = levenshtein("kitten", "sitting")
    assert isinstance(result, int)
    assert not isinstance(result, bool)


def test_returns_int_for_empty_inputs():
    assert isinstance(levenshtein("", ""), int)


# --- Longer strings with known answers (kept short for speed) ---

def test_longer_identical_strings():
    s = "abcdefghij"
    assert levenshtein(s, s) == 0


def test_shift_by_one_with_insert_and_delete():
    # delete leading 'a', append 'k' -> 2 edits
    assert levenshtein("abcdefghij", "bcdefghijk") == 2


def test_multiple_substitutions_in_longer_string():
    assert levenshtein("abcde", "xbcdy") == 2


def test_fully_disjoint_length_seven():
    assert levenshtein("abcdefg", "hijklmn") == 7


# --- Error conditions ---

def test_none_source_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(None, "abc")


def test_none_target_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein("abc", None)


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein(5, "abc")


def test_integer_target_raises_type_error():
    with pytest.raises(TypeError):
        levenshtein("abc", 5)
