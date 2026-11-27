import pytest

from lcs_length import lcs_length


# --- Spec examples ---

def test_spec_example_witch_sandwich():
    assert lcs_length('witch', 'sandwich') == 2


def test_spec_example_meow_homeowner():
    assert lcs_length('meow', 'homeowner') == 4


# --- Empty and minimal inputs ---

def test_both_empty_strings_return_zero():
    assert lcs_length('', '') == 0


@pytest.mark.parametrize('s, t', [('', 'abc'), ('abc', ''), ('', 'a'), ('a', '')])
def test_one_empty_string_returns_zero(s, t):
    assert lcs_length(s, t) == 0


def test_single_matching_characters_return_one():
    assert lcs_length('a', 'a') == 1


def test_single_non_matching_characters_return_zero():
    assert lcs_length('a', 'b') == 0


# --- Identical and disjoint strings ---

def test_identical_strings_return_full_length():
    assert lcs_length('abc', 'abc') == 3


def test_identical_longer_string_returns_full_length():
    assert lcs_length('abcdefghij', 'abcdefghij') == 10


def test_disjoint_alphabets_return_zero():
    assert lcs_length('abc', 'xyz') == 0


# --- Substring vs subsequence distinction ---

def test_common_subsequence_is_not_counted_as_substring():
    # 'ace' is a subsequence of 'abcde', but the longest common substring is 1.
    assert lcs_length('ace', 'abcde') == 1


def test_scattered_characters_do_not_combine():
    assert lcs_length('abxcd', 'abycd') == 2


def test_shared_middle_substring_found():
    assert lcs_length('abcdef', 'zcdemf') == 3


def test_longest_match_at_end_of_first_string():
    assert lcs_length('xyzabc', 'abc') == 3


def test_longest_match_at_start_of_second_string():
    assert lcs_length('abc', 'abcxyz') == 3


def test_longest_match_in_middle_of_both():
    assert lcs_length('xyzabcd', 'abcq') == 3


def test_match_at_both_boundaries_of_strings():
    assert lcs_length('xyz', 'xyz') == 3


def test_prefix_match():
    assert lcs_length('hello', 'help') == 3


def test_needle_inside_haystack():
    assert lcs_length('needle', 'haystack needle here') == 6


# --- Rotations and reorderings ---

def test_rotation_returns_length_of_rotated_block():
    assert lcs_length('abcd', 'bcda') == 3


def test_reversed_pair_of_two_chars():
    assert lcs_length('ab', 'ba') == 1


def test_rotated_string_with_shift_of_three():
    assert lcs_length('abcdefgh', 'efghabcd') == 4


def test_cyclic_rotation_of_longer_block():
    assert lcs_length('abc', 'cab') == 2


def test_fully_reversed_string_returns_one():
    assert lcs_length('abcdef', 'fedcba') == 1


# --- Repeated characters and overlaps ---

def test_repeated_characters_limited_by_shorter_string():
    assert lcs_length('aaaa', 'aa') == 2


def test_repeated_characters_full_shorter_length():
    assert lcs_length('aaaa', 'aaaaa') == 4


def test_overlapping_repeats_pattern():
    # 'bab' is common; 'abab' and 'baba' share no length-4 substring.
    assert lcs_length('abab', 'baba') == 3


def test_repeated_block_with_different_context():
    assert lcs_length('xabcx', 'yabcyabcy') == 3


def test_all_equal_characters_identical_strings():
    assert lcs_length('aaa', 'aaa') == 3


def test_repeated_prefix_block_inside_longer_run():
    assert lcs_length('aab', 'aaab') == 3


# --- Character handling ---

def test_case_sensitive_no_match():
    assert lcs_length('ABC', 'abc') == 0


def test_case_sensitive_partial_match():
    assert lcs_length('Abc', 'abc') == 2


def test_whitespace_counts_as_character():
    assert lcs_length('a b', 'b a') == 1


def test_space_within_common_substring():
    assert lcs_length('hi there', 'say hi there!') == 8


def test_digits_and_letters_mixed():
    assert lcs_length('abc123xyz', '99123zz') == 3


def test_unicode_common_substring():
    assert lcs_length('naïve', 'naïve café') == 5


def test_unicode_no_match_for_different_accents():
    assert lcs_length('café', 'cafe') == 3


# --- Symmetry ---

@pytest.mark.parametrize('s, t', [
    ('witch', 'sandwich'),
    ('meow', 'homeowner'),
    ('abcxdef', 'abcydef'),
    ('xabcx', 'yabcyabcy'),
    ('', 'abc'),
])
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


# --- Parametrized known values ---

@pytest.mark.parametrize('s, t, expected', [
    ('abcxdef', 'abcydef', 3),
    ('abc', 'ab', 2),
    ('ab', 'abc', 2),
    ('ab', 'cd', 0),
    ('a', 'aa', 1),
    ('hello world', 'world', 5),
    ('programming', 'gramming', 8),
    ('abcdefg', 'xbcdey', 4),
    ('abc', 'bcd', 2),
    ('xabcy', 'zabcw', 3),
    ('abcde', 'bcdxe', 3),
    ('mississippi', 'issip', 5),
    ('abracadabra', 'cadab', 5),
])
def test_known_values(s, t, expected):
    assert lcs_length(s, t) == expected


# --- Boundary and larger inputs ---

def test_long_identical_repeated_strings():
    assert lcs_length('a' * 200, 'a' * 200) == 200


def test_long_strings_with_embedded_needle():
    s = 'x' * 100 + 'needle' + 'y' * 100
    t = 'zzz' + 'needle' + 'qq'
    assert lcs_length(s, t) == 6


def test_long_strings_no_common_characters():
    assert lcs_length('a' * 150, 'b' * 150) == 0


def test_long_strings_common_block_at_end():
    s = 'q' * 120 + 'final'
    t = 'w' * 80 + 'final'
    assert lcs_length(s, t) == 5


# --- Error conditions ---

def test_first_argument_none_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(None, 'abc')


def test_second_argument_none_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length('abc', None)


def test_integer_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(123, 'abc')
