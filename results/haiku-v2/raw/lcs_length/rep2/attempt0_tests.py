import random

import pytest

from lcs_length import lcs_length


def _reference(s, t):
    """Brute-force longest common substring, used as an oracle."""
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if s[i:j] in t:
                best = max(best, j - i)
    return best


# --- Spec examples -----------------------------------------------------------

def test_spec_example_witch_sandwich():
    assert lcs_length('witch', 'sandwich') == 2


def test_spec_example_meow_homeowner():
    assert lcs_length('meow', 'homeowner') == 4


# --- Normal cases ------------------------------------------------------------

@pytest.mark.parametrize(
    "s, t, expected",
    [
        ('abc', 'abc', 3),
        ('abc', 'xyz', 0),
        ('abcdef', 'zcdemn', 3),       # 'cde'
        ('ab', 'ba', 1),
        ('abcd', 'bcda', 3),           # 'bcd'
        ('abracadabra', 'cadabra', 7), # whole of t
        ('hello world', 'world', 5),
        ('ababa', 'baba', 4),          # overlapping occurrences
        ('xyzabc', 'abcxyz', 3),
        ('aaaa', 'aa', 2),
        ('aaa', 'aaaaa', 3),
    ],
)
def test_normal_cases(s, t, expected):
    assert lcs_length(s, t) == expected


# --- Substring vs subsequence distinction ------------------------------------

def test_substring_not_subsequence():
    # 'ace' is a common subsequence, but no common substring longer than 1 exists.
    assert lcs_length('abcde', 'ace') == 1


def test_contiguous_block_beats_scattered_matches():
    # 'xyz' is contiguous in both; the scattered 'a','b' matches must not inflate the result.
    assert lcs_length('axbycz' + 'xyz', 'qxyzaqbq') == 3


def test_longer_block_at_end_of_one_string():
    s = 'x' * 50 + 'abc'
    t = 'abc' + 'x' * 50
    assert lcs_length(s, t) == 50


# --- Edge cases: empty and single characters ---------------------------------

@pytest.mark.parametrize(
    "s, t",
    [
        ('', ''),
        ('', 'abc'),
        ('abc', ''),
    ],
)
def test_empty_input_returns_zero(s, t):
    assert lcs_length(s, t) == 0


def test_single_char_match():
    assert lcs_length('a', 'a') == 1


def test_single_char_no_match():
    assert lcs_length('a', 'b') == 0


def test_single_char_against_longer_string_match():
    assert lcs_length('z', 'abcz') == 1


def test_single_char_against_longer_string_no_match():
    assert lcs_length('q', 'abcdefg') == 0


# --- Boundary and property checks --------------------------------------------

@pytest.mark.parametrize(
    "s, t",
    [
        ('meow', 'homeowner'),
        ('witch', 'sandwich'),
        ('abcde', 'ace'),
        ('abracadabra', 'cadabra'),
    ],
)
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


@pytest.mark.parametrize("s", ['', 'a', 'abc', 'hello world'])
def test_identical_strings_return_full_length(s):
    assert lcs_length(s, s) == len(s)


def test_one_is_substring_of_other():
    assert lcs_length('needle', 'haystackneedlehay') == 6


def test_prefix_match():
    assert lcs_length('abcdef', 'abcxyz') == 3


def test_suffix_match():
    assert lcs_length('xyzdef', 'abcdef') == 3


def test_case_sensitive():
    assert lcs_length('ABC', 'abc') == 0


def test_case_sensitive_partial():
    assert lcs_length('Abc', 'abc') == 2


def test_whitespace_is_compared():
    assert lcs_length(' a', 'a ') == 1


def test_unicode_characters():
    assert lcs_length('héllo', 'éllo') == 4


def test_returns_int_type():
    result = lcs_length('abc', 'bcd')
    assert isinstance(result, int)
    assert result == 2


# --- Sequence inputs (algorithm works on any indexable sequence) -------------

def test_list_inputs():
    assert lcs_length([1, 2, 3, 4], [2, 3, 5]) == 2


def test_list_inputs_no_common_element():
    assert lcs_length([1, 2], [3, 4]) == 0


# --- Error conditions ---------------------------------------------------------

def test_none_first_argument_raises():
    with pytest.raises(TypeError):
        lcs_length(None, 'abc')


def test_none_second_argument_raises():
    with pytest.raises(TypeError):
        lcs_length('abc', None)


def test_integer_argument_raises():
    with pytest.raises(TypeError):
        lcs_length(123, 'abc')


# --- Cross-check against brute-force oracle with fixed seed -------------------

def test_matches_brute_force_on_random_small_strings():
    rng = random.Random(12345)
    alphabet = 'ab'
    for _ in range(200):
        s = ''.join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        t = ''.join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        assert lcs_length(s, t) == _reference(s, t), (s, t)


# --- Performance sanity check -------------------------------------------------

def test_moderate_input_size():
    s = 'a' * 300
    t = 'a' * 300
    assert lcs_length(s, t) == 300


def test_moderate_input_size_with_block():
    block = 'qwertyuiop'
    s = 'z' * 150 + block + 'z' * 150
    t = 'y' * 100 + block + 'y' * 100
    assert lcs_length(s, t) == len(block)
