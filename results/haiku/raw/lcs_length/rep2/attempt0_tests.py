import pytest

from lcs_length import lcs_length


# ---------------------------------------------------------------------------
# Spec examples
# ---------------------------------------------------------------------------

def test_spec_example_witch_sandwich():
    assert lcs_length('witch', 'sandwich') == 2


def test_spec_example_meow_homeowner():
    assert lcs_length('meow', 'homeowner') == 4


# ---------------------------------------------------------------------------
# Normal cases (exact expected values)
# ---------------------------------------------------------------------------

BASIC_CASES = [
    ("abc", "abc", 3),                 # identical strings
    ("abc", "xyz", 0),                 # no common characters
    ("abcdefgh", "efgh", 4),           # suffix contained in s
    ("efgh", "abcdefgh", 4),           # reversed roles
    ("xxabcyy", "abc", 3),             # match in the middle
    ("abcxabc", "abc", 3),             # repeated occurrence, must not sum
    ("abcdxyz", "xyzabcd", 4),         # first candidate found is not longest
    ("abcXYZdef", "zzabcqq", 3),       # longest run is not at the end
    ("abxyzcd", "xyzab", 3),           # longest run is not at start
    ("abcd", "xabyabcz", 3),           # must reset after mismatches
    ("pqrst", "stpqr", 3),             # overlapping candidate runs
    ("mississippi", "issip", 5),       # repeated letters
    ("abcabcabc", "cabcab", 6),        # long match with repeated pattern
    ("hello world", "world", 5),       # whole word with space in s
    ("abc123xyz", "123", 3),           # digits
    ("naïve café", "café", 4),         # non-ASCII characters
]


@pytest.mark.parametrize("s, t, expected", BASIC_CASES,
                         ids=[f"basic-{i}" for i in range(len(BASIC_CASES))])
def test_basic_cases(s, t, expected):
    assert lcs_length(s, t) == expected


# ---------------------------------------------------------------------------
# Substring (contiguous) vs subsequence (non-contiguous)
# ---------------------------------------------------------------------------

SUBSTRING_NOT_SUBSEQUENCE_CASES = [
    ("abcde", "ace", 1),     # 'ace' is a subsequence, but only 1 char contiguous
    ("abcdef", "acf", 1),
    ("axbycz", "abc", 1),
    ("abc", "cba", 1),       # reversed order: only single chars match
    ("ab", "ba", 1),
]


@pytest.mark.parametrize("s, t, expected", SUBSTRING_NOT_SUBSEQUENCE_CASES)
def test_contiguous_not_subsequence(s, t, expected):
    assert lcs_length(s, t) == expected


# ---------------------------------------------------------------------------
# Repeated characters
# ---------------------------------------------------------------------------

REPEATED_CASES = [
    ("aaaa", "aa", 2),
    ("aa", "aaaa", 2),
    ("aaaa", "aaaaa", 4),
    ("aaa", "bbb", 0),
    ("aab", "baa", 2),
    ("abab", "baba", 3),
]


@pytest.mark.parametrize("s, t, expected", REPEATED_CASES)
def test_repeated_characters(s, t, expected):
    assert lcs_length(s, t) == expected


# ---------------------------------------------------------------------------
# Edge cases: empty strings and length-1 strings
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s, t, expected", [
    ("", "", 0),
    ("", "abc", 0),
    ("abc", "", 0),
    ("", "a", 0),
    ("a", "", 0),
])
def test_empty_string_inputs(s, t, expected):
    assert lcs_length(s, t) == expected


@pytest.mark.parametrize("s, t, expected", [
    ("a", "a", 1),
    ("a", "b", 0),
    ("z", "zzz", 1),
    ("xyz", "y", 1),
    (" ", " ", 1),
])
def test_single_character_inputs(s, t, expected):
    assert lcs_length(s, t) == expected


# ---------------------------------------------------------------------------
# Case sensitivity and whitespace
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s, t, expected", [
    ("ABC", "abc", 0),
    ("Abc", "abc", 2),
    ("a b", "b a", 1),
    ("a  b", "b  a", 2),
    ("tab\there", "here", 4),
])
def test_case_and_whitespace(s, t, expected):
    assert lcs_length(s, t) == expected


# ---------------------------------------------------------------------------
# Symmetry: lcs_length(s, t) == lcs_length(t, s)
# ---------------------------------------------------------------------------

SYMMETRY_PAIRS = [
    ("witch", "sandwich"),
    ("meow", "homeowner"),
    ("abcdxyz", "xyzabcd"),
    ("mississippi", "issip"),
    ("abcabcabc", "cabcab"),
    ("aab", "baa"),
    ("", "abc"),
]


@pytest.mark.parametrize("s, t", SYMMETRY_PAIRS)
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

def test_returns_plain_int():
    result = lcs_length("witch", "sandwich")
    assert isinstance(result, int)
    assert not isinstance(result, bool)


def test_returns_int_for_no_match():
    result = lcs_length("abc", "xyz")
    assert isinstance(result, int)
    assert result == 0


# ---------------------------------------------------------------------------
# Larger inputs (deterministic, fast)
# ---------------------------------------------------------------------------

def test_long_identical_runs():
    assert lcs_length("a" * 200, "a" * 150) == 150


def test_long_alternating_pattern():
    # s = "ab"*100 (length 200), t = "ba"*100 (length 200).
    # t[1:] = "ab"*99 + "a" is a substring of s, and no length-200 match exists.
    s = "ab" * 100
    t = "ba" * 100
    assert lcs_length(s, t) == 199


def test_long_match_embedded_in_noise():
    core = "QWERTYUIOP" * 10  # length 100
    s = "x" * 50 + core + "y" * 50
    t = "z" * 30 + core + "w" * 30
    assert lcs_length(s, t) == 100


def test_no_common_characters_long():
    assert lcs_length("a" * 200, "b" * 200) == 0


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s, t", [
    (None, "abc"),
    ("abc", None),
    (None, None),
    (5, "abc"),
    ("abc", 5),
])
def test_non_sequence_inputs_raise_type_error(s, t):
    with pytest.raises(TypeError):
        lcs_length(s, t)
