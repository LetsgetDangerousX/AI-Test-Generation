import random

import pytest

from lcs_length import lcs_length


# ---------------------------------------------------------------------------
# Reference implementation used only for deterministic cross-checking
# ---------------------------------------------------------------------------

def brute_force_longest_common_substring(s, t):
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if s[i:j] in t:
                best = max(best, j - i)
    return best


# ---------------------------------------------------------------------------
# Examples from the specification
# ---------------------------------------------------------------------------

def test_spec_example_witch_sandwich():
    assert lcs_length('witch', 'sandwich') == 2


def test_spec_example_meow_homeowner():
    assert lcs_length('meow', 'homeowner') == 4


# ---------------------------------------------------------------------------
# Edge cases: empty and minimal inputs
# ---------------------------------------------------------------------------

def test_both_empty_strings_returns_zero():
    assert lcs_length('', '') == 0


@pytest.mark.parametrize("s,t", [
    ('', 'abc'),
    ('abc', ''),
    ('', 'a'),
    ('a', ''),
])
def test_one_empty_string_returns_zero(s, t):
    assert lcs_length(s, t) == 0


def test_single_matching_character():
    assert lcs_length('a', 'a') == 1


def test_single_non_matching_character():
    assert lcs_length('a', 'b') == 0


def test_return_type_is_int():
    result = lcs_length('hello', 'yellow')
    assert type(result) is int
    assert result == 4  # "ello"


def test_return_type_is_int_for_zero_result():
    result = lcs_length('abc', 'xyz')
    assert type(result) is int
    assert result == 0


# ---------------------------------------------------------------------------
# No common characters
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s,t", [
    ('abc', 'def'),
    ('xyz', 'ABC'),
    ('12345', 'abcde'),
])
def test_no_shared_characters_returns_zero(s, t):
    assert lcs_length(s, t) == 0


def test_long_disjoint_runs_return_zero():
    assert lcs_length('a' * 200, 'b' * 200) == 0


def test_single_char_repeated_vs_absent_char():
    assert lcs_length('aaa', 'b') == 0


# ---------------------------------------------------------------------------
# Identical and containment cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s,expected", [
    ('a', 1),
    ('ab', 2),
    ('xyz', 3),
    ('banana', 6),
    ('mississippi', 11),
])
def test_identical_strings_return_their_length(s, expected):
    assert lcs_length(s, s) == expected


def test_long_identical_strings():
    s = 'x' * 500
    assert lcs_length(s, s) == 500


def test_one_string_is_substring_of_other():
    assert lcs_length('bcd', 'abcde') == 3


def test_substring_longer_string_is_first_argument():
    assert lcs_length('abcde', 'bcd') == 3


def test_suffix_match():
    assert lcs_length('abcdefgh', 'efgh') == 4


def test_prefix_match():
    assert lcs_length('abcdefgh', 'abcd') == 4


def test_match_only_at_end_of_both_strings():
    assert lcs_length('xyzab', 'ab') == 2


def test_match_at_start_of_first_and_end_of_second():
    assert lcs_length('abqq', 'qqab') == 2


def test_match_at_last_position_of_both_is_single_char():
    assert lcs_length('abz', 'xyz') == 1


def test_repeated_block_in_second_string():
    assert lcs_length('abc', 'abcabc') == 3


# ---------------------------------------------------------------------------
# Substring vs. subsequence distinction
# ---------------------------------------------------------------------------

def test_subsequence_is_not_substring():
    # LCS would be 3 ("ace"), but the longest common *substring* is 1.
    assert lcs_length('abcde', 'ace') == 1


def test_interleaved_letters_substring_is_one():
    assert lcs_length('axbycz', 'abc') == 1


def test_common_substring_not_at_start_or_end():
    assert lcs_length('xxabcyy', 'zzabcww') == 3


def test_longest_substring_is_not_first_match():
    # 'ab' occurs early in both strings, but 'xyz' is the longest common substring.
    assert lcs_length('abcxyzab', 'qqxyzrr') == 3


def test_shorter_match_shares_first_char_only():
    assert lcs_length('abcxyz', 'xyzabc') == 3


def test_match_shared_in_middle_only():
    assert lcs_length('abcd', 'xbcy') == 2


def test_single_shared_char_at_reversed_order():
    assert lcs_length('abc', 'cba') == 1


def test_rotated_string_longest_piece():
    # 'abcab' is common to both; 'abcabc' is not in 't'.
    assert lcs_length('abcabc', 'cabcab') == 5


# ---------------------------------------------------------------------------
# Repetition
# ---------------------------------------------------------------------------

def test_repeated_characters_overlap():
    assert lcs_length('aaaa', 'aa') == 2


def test_repeated_characters_longer_in_first():
    assert lcs_length('aaaaaa', 'aaa') == 3


def test_alternating_pattern_with_shift():
    # s[0:99] == t[1:100] == 'ab' * 49 + 'a'
    assert lcs_length('ab' * 50, 'ba' * 50) == 99


def test_overlapping_patterns_not_equal():
    # 'abab' and 'baba' share the common substring 'aba'.
    assert lcs_length('abab', 'baba') == 3


def test_two_runs_of_same_char_do_not_join():
    # 'aa' appears in both; the 'b' separator prevents a longer match.
    assert lcs_length('aab', 'baa') == 2


def test_run_length_resets_after_mismatch():
    # The 'X' breaks the first run; the longest shared run is 'aa'.
    assert lcs_length('aXaaY', 'aaa') == 2


def test_longer_run_found_before_shorter_run_is_kept():
    # 'aaa' is the longest shared run; the later 'b' must not reduce the result.
    assert lcs_length('aaaxb', 'aaab') == 3


# ---------------------------------------------------------------------------
# Case sensitivity and character classes
# ---------------------------------------------------------------------------

def test_comparison_is_case_sensitive():
    assert lcs_length('ABC', 'abc') == 0


def test_case_sensitive_partial_match():
    assert lcs_length('Hello', 'hello') == 4  # "ello"


def test_whitespace_is_significant():
    # Common substring "a " (length 2).
    assert lcs_length('a b', 'a  b') == 2


def test_digits_and_letters_mixed():
    assert lcs_length('abc123def', 'xx123yy') == 3


def test_punctuation_counts_as_characters():
    assert lcs_length('foo.bar', 'x.bar') == 4  # ".bar"


# ---------------------------------------------------------------------------
# Unicode
# ---------------------------------------------------------------------------

def test_unicode_accented_characters():
    assert lcs_length('héllo', 'hé') == 2


def test_unicode_cjk_characters():
    assert lcs_length('日本語テキスト', 'テキ') == 2


def test_unicode_no_common_characters():
    assert lcs_length('αβγ', 'δεζ') == 0


# ---------------------------------------------------------------------------
# Symmetry
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s,t,expected", [
    ('witch', 'sandwich', 2),
    ('meow', 'homeowner', 4),
    ('abcdef', 'zcdemf', 3),
    ('abcxyzab', 'qqxyzrr', 3),
    ('hello world', 'world hello', 5),
    ('', 'abc', 0),
])
def test_result_is_symmetric(s, t, expected):
    assert lcs_length(s, t) == expected
    assert lcs_length(t, s) == expected


# ---------------------------------------------------------------------------
# Known longer inputs
# ---------------------------------------------------------------------------

def test_hello_world_reordered():
    assert lcs_length('hello world', 'world hello') == 5


def test_longest_run_in_each_string():
    # s has runs of 'a' (300) and 'b' (150); t has runs of 'b' (200) and 'a' (100).
    # Longest common substring is the 'b' run of length 150.
    s = 'a' * 300 + 'b' * 150
    t = 'b' * 200 + 'a' * 100
    assert lcs_length(s, t) == 150


def test_medium_sentence_with_shared_phrase():
    s = 'the quick brown fox jumps over the lazy dog'
    t = 'a lazy dog sleeps while the quick brown cat watches'
    # "the quick brown " (including the trailing space) is common to both and has length 16.
    # The leading space before "the" is not available in s, since "the quick" starts s at index 0.
    assert lcs_length(s, t) == 16


def test_long_strings_with_single_shared_needle():
    s = 'x' * 400 + 'needle' + 'y' * 400
    t = 'z' * 100 + 'needle' + 'w' * 100
    assert lcs_length(s, t) == 6


def test_long_strings_match_at_far_end():
    s = 'q' * 500 + 'END'
    t = 'r' * 500 + 'END'
    assert lcs_length(s, t) == 3


def test_result_does_not_count_total_matches():
    # Many single-character matches, but the longest common substring is 'bababa' (length 6),
    # which occurs in s starting at index 1.
    assert lcs_length('abababab', 'bababa') == 6


# ---------------------------------------------------------------------------
# Cross-check against brute force on deterministic pseudo-random inputs
# ---------------------------------------------------------------------------

def _deterministic_pairs(count, max_len, alphabet, seed):
    rng = random.Random(seed)
    pairs = []
    for _ in range(count):
        s = ''.join(rng.choice(alphabet) for _ in range(rng.randint(0, max_len)))
        t = ''.join(rng.choice(alphabet) for _ in range(rng.randint(0, max_len)))
        pairs.append((s, t))
    return pairs


@pytest.mark.parametrize("s,t", _deterministic_pairs(150, 10, 'ab', seed=2024))
def test_matches_brute_force_binary_alphabet(s, t):
    assert lcs_length(s, t) == brute_force_longest_common_substring(s, t)


@pytest.mark.parametrize("s,t", _deterministic_pairs(100, 12, 'abcd', seed=99))
def test_matches_brute_force_four_letter_alphabet(s, t):
    assert lcs_length(s, t) == brute_force_longest_common_substring(s, t)


@pytest.mark.parametrize("s,t", _deterministic_pairs(40, 30, 'abc', seed=7))
def test_matches_brute_force_longer_strings(s, t):
    assert lcs_length(s, t) == brute_force_longest_common_substring(s, t)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_as_first_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(None, 'abc')


def test_none_as_second_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length('abc', None)


def test_integer_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(1, 'a')


def test_integer_as_second_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length('a', 1)
