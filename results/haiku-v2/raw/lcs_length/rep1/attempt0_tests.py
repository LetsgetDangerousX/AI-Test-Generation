import pytest

from lcs_length import lcs_length


# Spec examples
def test_spec_example_witch_sandwich():
    assert lcs_length('witch', 'sandwich') == 2


def test_spec_example_meow_homeowner():
    assert lcs_length('meow', 'homeowner') == 4


# Normal cases with known exact answers
@pytest.mark.parametrize(
    "s, t, expected",
    [
        ('abcdef', 'zabcy', 3),
        ('abcde', 'cde', 3),
        ('xabcd', 'abc', 3),
        ('xyzabc', 'abc', 3),
        ('abcdxyz', 'xyzabcd', 4),
        ('needle', 'haystackneedlehay', 6),
        ('abab', 'baba', 3),
        ('ab', 'ba', 1),
        ('aaab', 'baaa', 3),
        ('aaaa', 'aa', 2),
        ('aaaa', 'aaaaa', 4),
        ('a b c', 'b c d', 3),
        ('12345', '23456', 4),
        ('Hello', 'hello', 4),
        ('héllo wörld', 'wörld', 5),
        ('😀😁😂', '😁😂🤣', 2),
    ],
)
def test_normal_cases(s, t, expected):
    assert lcs_length(s, t) == expected


# Edge cases: empty strings
@pytest.mark.parametrize(
    "s, t",
    [
        ('', ''),
        ('', 'abc'),
        ('abc', ''),
        ('', 'a'),
        ('a', ''),
    ],
)
def test_empty_string_returns_zero(s, t):
    assert lcs_length(s, t) == 0


# Edge cases: no common characters
@pytest.mark.parametrize(
    "s, t",
    [
        ('abc', 'xyz'),
        ('a', 'b'),
        ('123', '456'),
        ('abc', 'ABC'),
    ],
)
def test_no_common_characters_returns_zero(s, t):
    assert lcs_length(s, t) == 0


# Boundary values: single characters
def test_single_matching_characters():
    assert lcs_length('a', 'a') == 1


def test_single_non_matching_characters():
    assert lcs_length('a', 'b') == 0


def test_single_char_contained_in_longer_string():
    assert lcs_length('z', 'xyzw') == 1


# Identical and containment boundaries
@pytest.mark.parametrize("text", ['abc', 'a', 'mississippi', 'x' * 50])
def test_identical_strings_return_full_length(text):
    assert lcs_length(text, text) == len(text)


def test_shorter_string_fully_contained_returns_its_length():
    assert lcs_length('abc', 'zzabczz') == 3


# Substring, not subsequence: characters must be contiguous
def test_subsequence_is_not_enough():
    # 'ace' is a subsequence of both, but no contiguous run of length 2 exists
    assert lcs_length('abcde', 'aXcXe') == 1


def test_interleaved_characters_not_counted_as_substring():
    assert lcs_length('axbxcx', 'abc') == 1


# Case sensitivity
def test_case_sensitive_no_match():
    assert lcs_length('ABC', 'abc') == 0


def test_case_sensitive_partial_match():
    assert lcs_length('Hello', 'hello') == 4


# Repeated characters
@pytest.mark.parametrize(
    "s, t, expected",
    [
        ('aaaaaaaa', 'aaa', 3),
        ('abababab', 'bababa', 6),
        ('aabbaabb', 'bbaabbaa', 6),
        ('aaaa', 'bbbb', 0),
    ],
)
def test_repeated_characters(s, t, expected):
    assert lcs_length(s, t) == expected


# Longer inputs with a unique, known common substring
def test_long_strings_with_embedded_common_word():
    s = 'x' * 100 + 'needle' + 'y' * 100
    t = 'zz' + 'needle' + 'qq'
    assert lcs_length(s, t) == 6


def test_longest_run_wins_over_shorter_runs():
    s = 'a' * 200 + 'b' * 50
    t = 'b' * 30 + 'a' * 100
    assert lcs_length(s, t) == 100


def test_longest_run_in_second_string():
    s = 'ab' * 20
    t = 'qqq' + 'abcabcabc' + 'zz'
    assert lcs_length(s, t) == 2


# Symmetry: argument order must not change the answer
@pytest.mark.parametrize(
    "s, t",
    [
        ('witch', 'sandwich'),
        ('meow', 'homeowner'),
        ('abcdxyz', 'xyzabcd'),
        ('abab', 'baba'),
        ('abcde', 'aXcXe'),
    ],
)
def test_symmetry(s, t):
    assert lcs_length(s, t) == lcs_length(t, s)


# Invariant: result is bounded by the shorter input length
@pytest.mark.parametrize(
    "s, t",
    [
        ('aaaa', 'aaaaaaaa'),
        ('abc', 'abcabcabc'),
        ('hello world', 'world hello'),
    ],
)
def test_result_bounded_by_shorter_length(s, t):
    assert lcs_length(s, t) <= min(len(s), len(t))


# Return type
def test_returns_int():
    assert isinstance(lcs_length('witch', 'sandwich'), int)


def test_returns_int_for_no_match():
    assert isinstance(lcs_length('abc', 'xyz'), int)


# Error conditions
def test_none_first_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(None, 'abc')


def test_none_second_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length('abc', None)


def test_integer_argument_raises_type_error():
    with pytest.raises(TypeError):
        lcs_length(5, 'abc')
