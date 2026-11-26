import random

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(sub, s):
    """Return True if `sub` can be obtained from `s` by deleting characters."""
    it = iter(s)
    return all(ch in it for ch in sub)


def reference_lcs_length(a, b):
    """Classic O(len(a) * len(b)) dynamic programming LCS length, used as an oracle."""
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b, 1):
            if ca == cb:
                cur.append(prev[j - 1] + 1)
            else:
                cur.append(max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def assert_valid_lcs(result, a, b):
    """Check the spec-level contract for any valid answer (ties allowed)."""
    assert isinstance(result, str), f"expected str, got {type(result).__name__}"
    assert is_subsequence(result, a), f"{result!r} is not a subsequence of {a!r}"
    assert is_subsequence(result, b), f"{result!r} is not a subsequence of {b!r}"
    expected_len = reference_lcs_length(a, b)
    assert len(result) == expected_len, (
        f"lcs({a!r}, {b!r}) returned {result!r} of length {len(result)}, "
        f"expected length {expected_len}"
    )


# ---------------------------------------------------------------------------
# Exact expected values (unique longest common subsequence)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("", "", ""),
        ("", "abc", ""),
        ("abc", "", ""),
        ("a", "", ""),
        ("", "a", ""),
        ("a", "a", "a"),
        ("a", "b", ""),
        ("abc", "abc", "abc"),
        ("abc", "xyz", ""),
        ("ab", "c", ""),
        ("ace", "abcde", "ace"),
        ("abcde", "ace", "ace"),
        ("abcdef", "acf", "acf"),
        ("acf", "abcdef", "acf"),
        ("a", "ab", "a"),
        ("zz", "z", "z"),
        ("axbycz", "abc", "abc"),
        ("xabcx", "abc", "abc"),
        ("abc", "xabcx", "abc"),
        ("AGGTAB", "GXTXAYB", "GTAB"),
        ("aaaa", "aa", "aa"),
        ("aaa", "aaaa", "aaa"),
        ("Abc", "abc", "bc"),
        ("a b", "ab", "ab"),
        ("h\u00e9llo", "hello", "hllo"),
        ("prefix_X_suffix", "prefix_Y_suffix", "prefix__suffix"),
        ("bl", "abc", "b"),
        ("ab", "ab", "ab"),
        ("aaa", "a", "a"),
        ("abc", "ac", "ac"),
        ("ac", "abc", "ac"),
        ("abcde", "xbxdx", "bd"),
        ("hello", "yellow", "ello"),
        ("a b c", "abc", "abc"),
        ("\u00f1\u65e5\u672c", "\u65e5\u672c\u00f1", "\u65e5\u672c"),
        ("\u00e9", "\u00e9", "\u00e9"),
        ("abc", "abcxyz", "abc"),
        ("xyz", "abcxyz", "xyz"),
        ("q" * 100 + "z", "z", "z"),
        ("z", "q" * 100 + "z", "z"),
    ],
)
def test_exact_expected_value(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Ties: any longest common subsequence is acceptable per the spec
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "cba"),
        ("ab", "ba"),
        ("abcdef", "fedcba"),
        ("abab", "baba"),
        ("headache", "pentadactyl"),
        ("kitten", "sitting"),
        ("ABCBDAB", "BDCABA"),
        ("XMJYAUZ", "MZJAWXU"),
        ("12345", "54321"),
        ("abcd", "dcba"),
        ("1234", "4321"),
        ("a.b", "b.a"),
        ("xay", "ya"),
    ],
)
def test_tie_cases_return_valid_longest_subsequence(a, b):
    assert_valid_lcs(longest_common_subsequence(a, b), a, b)


def test_headache_example_from_spec_has_length_five():
    result = longest_common_subsequence("headache", "pentadactyl")
    assert len(result) == 5
    assert_valid_lcs(result, "headache", "pentadactyl")


# ---------------------------------------------------------------------------
# Empty-input edge cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s", ["", "a", "abc", "hello world", "zzzz"])
def test_empty_first_argument_returns_empty(s):
    assert longest_common_subsequence("", s) == ""


@pytest.mark.parametrize("s", ["", "a", "abc", "hello world", "zzzz"])
def test_empty_second_argument_returns_empty(s):
    assert longest_common_subsequence(s, "") == ""


def test_both_empty_returns_empty_string_type():
    result = longest_common_subsequence("", "")
    assert result == ""
    assert isinstance(result, str)


def test_nonempty_result_is_str_type():
    result = longest_common_subsequence("abc", "xbz")
    assert result == "b"
    assert isinstance(result, str)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_non_string_first_argument_raises_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence(5, "abc")


def test_non_string_second_argument_raises_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence("abc", 5)


@pytest.mark.parametrize("bad", [1, 2.5, 3j])
def test_numeric_arguments_raise_type_error_in_either_position(bad):
    with pytest.raises(TypeError):
        longest_common_subsequence(bad, "abc")
    with pytest.raises(TypeError):
        longest_common_subsequence("abc", bad)


def test_mixed_nonempty_int_and_str_raises_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence("abc", 5)


# ---------------------------------------------------------------------------
# Identity and structural properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s", ["a", "ab", "abc", "banana", "mississippi", "x y z"])
def test_identical_strings_return_the_string(s):
    assert longest_common_subsequence(s, s) == s


@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "abd"),
        ("headache", "pentadactyl"),
        ("abcdef", "fedcba"),
        ("aab", "baa"),
        ("abcb", "bcba"),
    ],
)
def test_symmetry_in_length_and_validity(a, b):
    forward = longest_common_subsequence(a, b)
    backward = longest_common_subsequence(b, a)
    assert len(forward) == len(backward)
    assert_valid_lcs(forward, a, b)
    assert_valid_lcs(backward, b, a)


@pytest.mark.parametrize(
    "a, b",
    [
        ("abc", "abd"),
        ("abcdefg", "gfedcba"),
        ("aaaaa", "aa"),
        ("xyz", "xyzxyz"),
        ("q", "qqqq"),
    ],
)
def test_result_length_bounded_by_shorter_input(a, b):
    result = longest_common_subsequence(a, b)
    assert len(result) <= min(len(a), len(b))


@pytest.mark.parametrize(
    "a, b",
    [
        ("abcd", "abcd"),
        ("abc", "xaybzc"),
        ("xaybzc", "abc"),
    ],
)
def test_result_is_subsequence_of_both_inputs(a, b):
    result = longest_common_subsequence(a, b)
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)


def test_result_for_no_shared_characters_is_empty_regardless_of_length():
    assert longest_common_subsequence("aaaa", "bbbbbb") == ""


def test_case_sensitivity_is_respected():
    assert longest_common_subsequence("ABC", "abc") == ""
    assert longest_common_subsequence("aBc", "abc") == "ac"


def test_shared_prefix_and_suffix_are_kept():
    assert longest_common_subsequence("prefix_X_suffix", "prefix_Y_suffix") == "prefix__suffix"


def test_single_shared_char_at_different_positions():
    assert longest_common_subsequence("xxxq", "qyyy") == "q"


def test_result_never_longer_than_either_input():
    a, b = "abcdefgh", "hgfedcbaxyz"
    result = longest_common_subsequence(a, b)
    assert len(result) <= len(a)
    assert len(result) <= len(b)


# ---------------------------------------------------------------------------
# Deterministic randomized checks against the DP oracle (fixed seed)
# ---------------------------------------------------------------------------

def test_random_small_strings_match_reference_length():
    rng = random.Random(20240601)
    for _ in range(150):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
        result = longest_common_subsequence(a, b)
        assert is_subsequence(result, a), f"{result!r} not subsequence of {a!r}"
        assert is_subsequence(result, b), f"{result!r} not subsequence of {b!r}"
        assert len(result) == reference_lcs_length(a, b), (
            f"lcs({a!r}, {b!r}) = {result!r}"
        )


def test_random_binary_alphabet_matches_reference_length():
    rng = random.Random(7)
    for _ in range(100):
        a = "".join(rng.choice("01") for _ in range(rng.randint(1, 7)))
        b = "".join(rng.choice("01") for _ in range(rng.randint(1, 7)))
        assert_valid_lcs(longest_common_subsequence(a, b), a, b)


def test_random_four_letter_alphabet_matches_reference_length():
    rng = random.Random(991)
    for _ in range(100):
        a = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 7)))
        b = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 7)))
        assert_valid_lcs(longest_common_subsequence(a, b), a, b)


# ---------------------------------------------------------------------------
# Boundary / scale checks (kept small enough to run quickly)
# ---------------------------------------------------------------------------

def test_long_identical_repeated_string_returns_itself():
    s = "a" * 200
    assert longest_common_subsequence(s, s) == s


def test_long_alternating_identical_string_returns_itself():
    s = "ab" * 100
    assert longest_common_subsequence(s, s) == s


def test_long_identical_string_with_mismatch_in_middle_returns_itself():
    s = "a" * 150 + "b" + "c" * 50
    assert longest_common_subsequence(s, s) == s


def test_single_char_against_long_string_with_that_char():
    assert longest_common_subsequence("z", "a" * 50 + "z" + "b" * 50) == "z"


def test_long_string_with_one_differing_char_at_end():
    a = "a" * 100 + "x"
    b = "a" * 100 + "y"
    assert longest_common_subsequence(a, b) == "a" * 100
