import random

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(sub, seq):
    """Return True if `sub` can be obtained from `seq` by deleting characters."""
    it = iter(seq)
    return all(ch in it for ch in sub)


def reference_lcs_length(a, b):
    """Iterative dynamic-programming LCS length, used as an independent oracle."""
    prev = [0] * (len(b) + 1)
    for ca in a:
        curr = [0] * (len(b) + 1)
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                curr[j] = prev[j - 1] + 1
            else:
                curr[j] = max(prev[j], curr[j - 1])
        prev = curr
    return prev[-1]


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_headache_pentadactyl():
    assert longest_common_subsequence('headache', 'pentadactyl') == 'eadac'


# ---------------------------------------------------------------------------
# Empty-input edge cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b", [
    ('', ''),
    ('', 'abc'),
    ('abc', ''),
    ('', 'a'),
    ('a', ''),
])
def test_empty_input_returns_empty_string(a, b):
    assert longest_common_subsequence(a, b) == ''


# ---------------------------------------------------------------------------
# Single-character boundaries
# ---------------------------------------------------------------------------

def test_single_matching_characters():
    assert longest_common_subsequence('a', 'a') == 'a'


def test_single_non_matching_characters():
    assert longest_common_subsequence('a', 'b') == ''


@pytest.mark.parametrize("a, b, expected", [
    ('a', 'xaxa', 'a'),
    ('xaxa', 'a', 'a'),
    ('z', 'abcz', 'z'),
    ('abcz', 'z', 'z'),
])
def test_single_character_vs_longer_string(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Identical, disjoint, and containment cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("s", [
    'abc',
    'hello',
    'a',
    'abcdefghijklmnopqrstuvwxyz',
])
def test_identical_strings_return_themselves(s):
    assert longest_common_subsequence(s, s) == s


@pytest.mark.parametrize("a, b", [
    ('abc', 'def'),
    ('xyz', 'abc'),
    ('aaa', 'bbb'),
    ('12345', 'abcde'),
])
def test_disjoint_alphabets_return_empty(a, b):
    assert longest_common_subsequence(a, b) == ''


@pytest.mark.parametrize("a, b, expected", [
    ('abcdef', 'abc', 'abc'),
    ('abc', 'abcdef', 'abc'),
    ('abcdef', 'def', 'def'),
    ('def', 'abcdef', 'def'),
    ('abcdef', 'bcd', 'bcd'),
])
def test_one_string_contained_in_other(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Exact values with unique answers
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b, expected", [
    ('abcde', 'ace', 'ace'),
    ('ace', 'abcde', 'ace'),
    ('abcdefgh', 'acegikm', 'aceg'),
    ('Hello', 'hello', 'ello'),
    ('héllo', 'hello', 'hllo'),
    ('a1b2', '12', '12'),
    ('a b', 'ab', 'ab'),
])
def test_exact_expected_values(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


def test_result_respects_order_of_first_string():
    # 'ab' and 'ba' share only length-1 subsequences.
    result = longest_common_subsequence('ab', 'ba')
    assert len(result) == 1
    assert result in ('a', 'b')


def test_order_matters_no_length_two_match():
    result = longest_common_subsequence('xyz', 'zyx')
    assert len(result) == 1
    assert result in ('x', 'y', 'z')


def test_reversed_string_has_only_single_character_match():
    result = longest_common_subsequence('abcd', 'dcba')
    assert len(result) == 1
    assert result in ('a', 'b', 'c', 'd')


def test_prefix_mismatch_then_match_inside_string():
    # 'xa' vs 'ax': only one common letter can be kept in order.
    result = longest_common_subsequence('xa', 'ax')
    assert len(result) == 1
    assert result in ('a', 'x')


# ---------------------------------------------------------------------------
# Repeated characters
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b, expected", [
    ('aaaa', 'aa', 'aa'),
    ('aa', 'aaaa', 'aa'),
    ('aaa', 'aaaa', 'aaa'),
    ('aaaaaa', 'aaa', 'aaa'),
    ('abab', 'baba', 'aba'),
])
def test_repeated_characters(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Tie cases: any maximal-length common subsequence is acceptable
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b, expected_len", [
    ('ABCBDAB', 'BDCAB', 4),
    ('AGGTAB', 'GXTXAYB', 4),
    ('abc', 'cba', 1),
    ('abcbdab', 'bdcaba', 4),
])
def test_tie_cases_have_correct_length_and_are_common(a, b, expected_len):
    result = longest_common_subsequence(a, b)
    assert len(result) == expected_len
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)


# ---------------------------------------------------------------------------
# Symmetry
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b", [
    ('headache', 'pentadactyl'),
    ('ABCBDAB', 'BDCAB'),
    ('abcdefgh', 'acegikm'),
    ('xyz', 'zyxw'),
])
def test_length_is_symmetric(a, b):
    assert len(longest_common_subsequence(a, b)) == len(longest_common_subsequence(b, a))


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b", [
    ('', ''),
    ('abc', 'def'),
    ('abc', 'abc'),
    ('headache', 'pentadactyl'),
])
def test_return_type_is_str(a, b):
    assert isinstance(longest_common_subsequence(a, b), str)


# ---------------------------------------------------------------------------
# Seeded property-style tests (inputs kept short: the implementation is
# exponential on mismatching inputs, so sizes are capped at 7)
# ---------------------------------------------------------------------------

def _seeded_pairs(count, max_len, alphabet, seed):
    rng = random.Random(seed)
    pairs = []
    for _ in range(count):
        la = rng.randint(0, max_len)
        lb = rng.randint(0, max_len)
        a = ''.join(rng.choice(alphabet) for _ in range(la))
        b = ''.join(rng.choice(alphabet) for _ in range(lb))
        pairs.append((a, b))
    return pairs


@pytest.mark.parametrize("a, b", _seeded_pairs(150, 7, 'ab', seed=1234))
def test_binary_alphabet_result_is_maximal_common_subsequence(a, b):
    result = longest_common_subsequence(a, b)
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)
    assert len(result) == reference_lcs_length(a, b)


@pytest.mark.parametrize("a, b", _seeded_pairs(100, 7, 'abcd', seed=5678))
def test_four_letter_alphabet_result_is_maximal_common_subsequence(a, b):
    result = longest_common_subsequence(a, b)
    assert is_subsequence(result, a)
    assert is_subsequence(result, b)
    assert len(result) == reference_lcs_length(a, b)


# ---------------------------------------------------------------------------
# Boundary: longer inputs that stay fast (matches are linear-time; only
# short mismatching tails are explored)
# ---------------------------------------------------------------------------

def test_long_identical_strings():
    s = 'x' * 200
    assert longest_common_subsequence(s, s) == s


def test_long_common_prefix_then_short_disjoint_tails():
    a = 'x' * 200 + 'abc'
    b = 'x' * 200 + 'def'
    assert longest_common_subsequence(a, b) == 'x' * 200


def test_long_single_character_against_long_string():
    # 'a' can only be matched once; the recursion along b is linear.
    a = 'a'
    b = 'b' * 200 + 'a' + 'b' * 200
    assert longest_common_subsequence(a, b) == 'a'


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_non_subscriptable_second_argument_raises_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence('abc', 5)


def test_non_subscriptable_second_argument_with_nonempty_first_raises_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence('xyz', 3.14)


def test_non_subscriptable_first_argument_raises_type_error():
    with pytest.raises(TypeError):
        longest_common_subsequence(5, 'abc')
