import pytest

from lcs_length import lcs_length


# ---------- Spec examples ----------

def test_spec_example_witch_sandwich():
    assert lcs_length('witch', 'sandwich') == 2


def test_spec_example_meow_homeowner():
    assert lcs_length('meow', 'homeowner') == 4


# ---------- Return type ----------

def test_returns_int_type():
    result = lcs_length('abc', 'bcd')
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# ---------- Empty inputs ----------

@pytest.mark.parametrize("s, t", [
    ('', ''),
    ('', 'abc'),
    ('abc', ''),
])
def test_empty_string_yields_zero(s, t):
    assert lcs_length(s, t) == 0


# ---------- Trivial single-character cases ----------

def test_single_matching_character():
    assert lcs_length('a', 'a') == 1


def test_single_non_matching_character():
    assert lcs_length('a', 'b') == 0


def test_single_char_contained_in_longer_string():
    assert lcs_length('x', 'abxcd') == 1


def test_single_char_absent_from_longer_string():
    assert lcs_length('z', 'abxcd') == 0


# ---------- Identical and disjoint strings ----------

@pytest.mark.parametrize("s", ['a', 'abc', 'hello world', 'abcdefghij'])
def test_identical_strings_return_full_length(s):
    assert lcs_length(s, s) == len(s)


def test_completely_disjoint_alphabets():
    assert lcs_length('abc', 'xyz') == 0


def test_disjoint_with_longer_strings():
    assert lcs_length('aaaaaaa', 'bbbbbbbbb') == 0


# ---------- Substring vs subsequence distinction ----------

def test_subsequence_is_not_substring():
    # 'ace' is a subsequence of 'abcde' but not a substring; longest common
    # substring is a single character.
    assert lcs_length('abcde', 'ace') == 1


def test_interleaved_characters_not_counted():
    assert lcs_length('axbxcx', 'abc') == 1


def test_full_contained_substring():
    assert lcs_length('abcdef', 'cde') == 3


def test_contained_substring_reversed_role():
    assert lcs_length('cde', 'abcdef') == 3


# ---------- Match position independence ----------

def test_longest_match_not_at_end_of_first_string():
    # 'abc' matches in the middle of the first string, not at its last index.
    assert lcs_length('abcxyz', 'zzabcq') == 3


def test_longest_match_at_start():
    assert lcs_length('abcxyz', 'abcqq') == 3


def test_longest_match_in_middle_of_both():
    assert lcs_length('XXXabcYYY', 'QabcZ') == 3


def test_longest_match_surrounded_by_noise():
    assert lcs_length('abXYZcd', 'abcdXYZ') == 3


# ---------- Repetition ----------

def test_repeated_characters_limited_by_shorter():
    assert lcs_length('aaaa', 'aa') == 2


def test_repeated_characters_longer_second_string():
    assert lcs_length('aaaa', 'aaaaa') == 4


def test_repeated_pattern_in_longer_context():
    assert lcs_length('zzzabcabcabc', 'abcabc') == 6


def test_single_repeated_char_no_match_on_other_chars():
    assert lcs_length('aaaa', 'bbbb') == 0


# ---------- Ordering and symmetry ----------

def test_two_char_swap_has_length_one():
    assert lcs_length('ab', 'ba') == 1


@pytest.mark.parametrize("s, t", [
    ('witch', 'sandwich'),
    ('meow', 'homeowner'),
    ('abcde', 'ace'),
    ('abcd', 'bcda'),
    ('aaaa', 'aaaaa'),
    ('the quick brown fox', 'a quick brown dog'),
])
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


# ---------- Case sensitivity ----------

def test_case_sensitive_no_match():
    assert lcs_length('ABC', 'abc') == 0


def test_case_sensitive_partial_match():
    assert lcs_length('ABCdef', 'xxdefABC') == 3


# ---------- Whitespace and punctuation ----------

def test_whitespace_counts_as_character():
    assert lcs_length('a b', 'b a') == 1


def test_longer_phrase_with_spaces():
    assert lcs_length('the quick brown fox', 'a quick brown dog') == 13


def test_punctuation_counts_as_character():
    assert lcs_length('hi!!', 'oh!!!') == 2


# ---------- Unicode ----------

def test_unicode_substring_match():
    assert lcs_length('naïve café', 'café') == 4


def test_unicode_no_match():
    assert lcs_length('żółw', 'abc') == 0


# ---------- Larger inputs (still fast) ----------

def test_large_uniform_strings():
    assert lcs_length('a' * 200, 'a' * 150) == 150


def test_large_strings_with_single_embedded_block():
    block = 'qwertyuiop'
    s = 'x' * 100 + block + 'y' * 100
    t = 'z' * 50 + block + 'w' * 50
    assert lcs_length(s, t) == len(block)


# ---------- Error conditions ----------

def test_none_first_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(None, 'abc')


def test_none_second_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length('abc', None)


def test_integer_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(123, 'abc')
