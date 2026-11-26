import random

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(sub, s):
    """Return True if `sub` can be obtained from `s` by deleting characters."""
    it = iter(s)
    return all(ch in it for ch in sub)


def reference_lcs_length(a, b):
    """Independent iterative DP used only to compute the expected LCS length."""
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[n]


# Fixed-seed random pairs, kept short so the exponential recursion stays fast.
_RNG = random.Random(20240601)
RANDOM_PAIRS = [
    (
        "".join(_RNG.choice("abc") for _ in range(_RNG.randint(0, 7))),
        "".join(_RNG.choice("abc") for _ in range(_RNG.randint(0, 7))),
    )
    for _ in range(150)
]


# ---------------------------------------------------------------------------
# Spec example and classic exact-answer cases (answers are unique)
# ---------------------------------------------------------------------------

def test_spec_example_headache_pentadactyl():
    assert longest_common_subsequence("headache", "pentadactyl") == "eadac"


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("AGGTAB", "GXTXAYB", "GTAB"),
        ("abcde", "ace", "ace"),
        ("ace", "abcde", "ace"),
        ("xab", "ayb", "ab"),
        ("abc", "abc", "abc"),
        ("abc", "a", "a"),
        ("a", "abc", "a"),
        ("abc", "c", "c"),
        ("c", "abc", "c"),
        ("hello", "hello world", "hello"),
        ("world", "hello world", "world"),
        ("hello world", "world", "world"),
    ],
)
def test_unique_answer_cases(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Empty and boundary inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ("", ""),
        ("", "abc"),
        ("abc", ""),
        ("", "a"),
        ("a", ""),
    ],
)
def test_empty_input_returns_empty_string(a, b):
    assert longest_common_subsequence(a, b) == ""


@pytest.mark.parametrize(
    "a, b",
    [
        ("a", "a"),
        ("a", "b"),
        ("z", "z"),
    ],
)
def test_single_character_inputs(a, b):
    expected = a if a == b else ""
    assert longest_common_subsequence(a, b) == expected


def test_returns_str_type():
    result = longest_common_subsequence("headache", "pentadactyl")
    assert isinstance(result, str)


def test_returns_str_type_when_empty():
    assert isinstance(longest_common_subsequence("", "x"), str)


# ---------------------------------------------------------------------------
# No common characters
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "xyz"),
        ("aaaa", "bbbb"),
        ("abcdef", "uvw"),
        ("a", "zzzzzz"),
    ],
)
def test_no_common_characters_returns_empty(a, b):
    assert longest_common_subsequence(a, b) == ""


# ---------------------------------------------------------------------------
# Ties: any answer of maximal length is acceptable
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected_length",
    [
        ("ab", "ba", 1),
        ("abab", "baba", 3),
        ("ABCBDAB", "BDCABA", 4),
        ("abcd", "dcba", 1),
    ],
)
def test_tied_answers_have_correct_length_and_are_common(a, b, expected_length):
    result = longest_common_subsequence(a, b)
    assert len(result) == expected_length
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)


def test_tie_between_two_single_letters_returns_one_of_them():
    assert longest_common_subsequence("ab", "ba") in ("a", "b")


# ---------------------------------------------------------------------------
# Repeated characters
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("aa", "aa", "aa"),
        ("aaaa", "aa", "aa"),
        ("aaaaa", "aaa", "aaa"),
        ("abab", "aa", "aa"),
        ("aabb", "bbaa", "aa"),
    ],
)
def test_repeated_characters(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Character handling: case, whitespace, punctuation, unicode
# ---------------------------------------------------------------------------

def test_case_sensitive_matching():
    assert longest_common_subsequence("Abc", "abc") == "bc"


def test_case_sensitive_no_match_across_cases():
    assert longest_common_subsequence("ABC", "abc") == ""


def test_whitespace_is_treated_as_a_character():
    assert longest_common_subsequence("a b", "ab") == "ab"


def test_whitespace_in_both_strings_is_kept():
    assert longest_common_subsequence("a b", "a b") == "a b"


def test_punctuation_is_treated_as_a_character():
    assert longest_common_subsequence("a.b.c", "abc") == "abc"


def test_tab_and_space_are_distinct():
    assert longest_common_subsequence("a\tb", "a b") == "ab"


def test_unicode_characters():
    assert longest_common_subsequence("héllo", "hello") == "hllo"


def test_unicode_identical_strings():
    assert longest_common_subsequence("naïve café", "naïve café") == "naïve café"


# ---------------------------------------------------------------------------
# Order preservation: a subsequence must keep relative order
# ---------------------------------------------------------------------------

def test_order_matters_reversed_string_gives_single_char():
    result = longest_common_subsequence("abc", "cba")
    assert len(result) == 1
    assert result in ("a", "b", "c")


def test_order_is_preserved_in_result():
    assert longest_common_subsequence("abcxyz", "xaybzc") == "abc"


# ---------------------------------------------------------------------------
# Longer deterministic inputs
# ---------------------------------------------------------------------------

def test_long_identical_strings_return_themselves():
    s = "ab" * 20
    assert longest_common_subsequence(s, s) == s


def test_long_prefix_match():
    a = "x" * 30
    b = "x" * 25
    assert longest_common_subsequence(a, b) == "x" * 25


def test_shorter_string_is_subsequence_of_longer():
    long_s = "a1b2c3d4e5f6"
    short_s = "abcdef"
    assert longest_common_subsequence(long_s, short_s) == short_s
    assert longest_common_subsequence(short_s, long_s) == short_s


# ---------------------------------------------------------------------------
# Property checks on fixed-seed random inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b", RANDOM_PAIRS, ids=[f"pair{i}" for i in range(len(RANDOM_PAIRS))])
def test_random_pairs_result_is_common_subsequence(a, b):
    result = longest_common_subsequence(a, b)
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)


@pytest.mark.parametrize("a, b", RANDOM_PAIRS, ids=[f"pair{i}" for i in range(len(RANDOM_PAIRS))])
def test_random_pairs_length_is_optimal(a, b):
    result = longest_common_subsequence(a, b)
    assert len(result) == reference_lcs_length(a, b)


@pytest.mark.parametrize("a, b", RANDOM_PAIRS[:50], ids=[f"pair{i}" for i in range(50)])
def test_random_pairs_length_is_symmetric(a, b):
    assert len(longest_common_subsequence(a, b)) == len(longest_common_subsequence(b, a))


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        (5, "abc"),
        ("abc", 5),
        (1.5, "abc"),
        ("abc", 1.5),
    ],
)
def test_non_sequence_input_raises_type_error(a, b):
    with pytest.raises(TypeError):
        longest_common_subsequence(a, b)
