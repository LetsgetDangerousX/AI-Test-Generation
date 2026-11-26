import itertools

import pytest

from longest_common_subsequence import longest_common_subsequence


def is_subsequence(sub, s):
    """Return True if `sub` can be obtained from `s` by deleting characters."""
    it = iter(s)
    return all(ch in it for ch in sub)


def reference_lcs_length(a, b):
    """Classic O(len(a) * len(b)) dynamic-programming LCS length."""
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


def assert_valid_lcs(a, b, result):
    """Check that result is a common subsequence of a and b with maximal length."""
    assert isinstance(result, str)
    assert is_subsequence(result, a), f"{result!r} is not a subsequence of {a!r}"
    assert is_subsequence(result, b), f"{result!r} is not a subsequence of {b!r}"
    assert len(result) == reference_lcs_length(a, b), (
        f"LCS of {a!r} and {b!r} should have length "
        f"{reference_lcs_length(a, b)}, got {len(result)} ({result!r})"
    )


# ---------------------------------------------------------------------------
# Spec example and exact-answer cases (answers are unique for these inputs)
# ---------------------------------------------------------------------------

def test_spec_example_exact():
    assert longest_common_subsequence('headache', 'pentadactyl') == 'eadac'


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ('ABCDGH', 'AEDFHR', 'ADH'),
        ('AGGTAB', 'GXTXAYB', 'GTAB'),
        ('abcde', 'ace', 'ace'),
        ('abc', 'abcdef', 'abc'),
        ('xabc', 'abc', 'abc'),
        ('aaaa', 'aa', 'aa'),
        ('abc', 'abc', 'abc'),
        ('a', 'a', 'a'),
    ],
)
def test_exact_expected_values(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Cases with no common subsequence
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ('abc', 'def'),
        ('a', 'b'),
        ('ABC', 'abc'),          # comparison is case-sensitive
        ('aaaa', 'bbbb'),
        ('abcdefgh', 'ijklmnop'),
    ],
)
def test_no_common_letters_returns_empty(a, b):
    assert longest_common_subsequence(a, b) == ''


# ---------------------------------------------------------------------------
# Empty-string edge cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ('', ''),
        ('', 'abc'),
        ('abc', ''),
        ('', 'a'),
        ('a', ''),
    ],
)
def test_empty_inputs_return_empty_string(a, b):
    result = longest_common_subsequence(a, b)
    assert result == ''
    assert isinstance(result, str)


# ---------------------------------------------------------------------------
# Single-character boundary cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        ('x', 'x', 'x'),
        ('x', 'xxxx', 'x'),
        ('xxxx', 'x', 'x'),
        ('q', 'abcq', 'q'),
        ('qabc', 'q', 'q'),
    ],
)
def test_single_character_boundaries(a, b, expected):
    assert longest_common_subsequence(a, b) == expected


# ---------------------------------------------------------------------------
# Ties: several LCS of equal length exist, so check validity and length
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ('ab', 'ba'),
        ('abcabc', 'cba'),
        ('abc', 'cab'),
        ('abab', 'baba'),
        ('ABCBDAB', 'BDCABA'),
        ('pentadactyl', 'headache'),
    ],
)
def test_ties_return_valid_maximal_lcs(a, b):
    assert_valid_lcs(a, b, longest_common_subsequence(a, b))


# ---------------------------------------------------------------------------
# Structural properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [
        ('headache', 'pentadactyl'),
        ('AGGTAB', 'GXTXAYB'),
        ('ABCBDAB', 'BDCABA'),
        ('abcdef', 'fedcba'),
    ],
)
def test_symmetry_of_lcs_length(a, b):
    forward = longest_common_subsequence(a, b)
    backward = longest_common_subsequence(b, a)
    assert len(forward) == len(backward)
    assert_valid_lcs(b, a, backward)


@pytest.mark.parametrize(
    "a, b",
    [
        ('abcdefgh', 'hgfedcba'),
        ('aabbcc', 'ccbbaa'),
        ('hello', 'world'),
    ],
)
def test_result_length_bounded_by_shorter_input(a, b):
    result = longest_common_subsequence(a, b)
    assert len(result) <= min(len(a), len(b))
    assert_valid_lcs(a, b, result)


def test_identical_strings_return_themselves():
    s = 'thequickbrownfox'
    assert longest_common_subsequence(s, s) == s


def test_result_order_follows_both_inputs():
    # Result must preserve the left-to-right order seen in both strings,
    # so a reversed or sorted answer must be rejected.
    result = longest_common_subsequence('abcdef', 'ace')
    assert result == 'ace'
    assert result != ''.join(sorted(result)) or result == 'ace'
    assert_valid_lcs('abcdef', 'ace', result)


# ---------------------------------------------------------------------------
# Long inputs (kept moderate because the recursion is not memoized)
# ---------------------------------------------------------------------------

def test_long_identical_runs():
    s = 'a' * 200
    assert longest_common_subsequence(s, s) == s


def test_long_prefix_match():
    a = 'z' * 150
    b = 'z' * 150 + 'junk'
    assert longest_common_subsequence(a, b) == a


def test_long_disjoint_alphabets():
    assert longest_common_subsequence('a' * 8, 'b' * 8) == ''


def test_long_interleaved_match():
    a = 'a1b2c3d4e5'
    b = 'abcde'
    assert longest_common_subsequence(a, b) == 'abcde'


# ---------------------------------------------------------------------------
# Exhaustive small-input check over small alphabets (deterministic)
# ---------------------------------------------------------------------------

def _all_strings(alphabet, max_len):
    for n in range(max_len + 1):
        for tup in itertools.product(alphabet, repeat=n):
            yield ''.join(tup)


def test_exhaustive_binary_strings_up_to_length_4():
    strings = list(_all_strings('ab', 4))
    for a in strings:
        for b in strings:
            assert_valid_lcs(a, b, longest_common_subsequence(a, b))


def test_exhaustive_ternary_strings_up_to_length_3():
    strings = list(_all_strings('abc', 3))
    for a in strings:
        for b in strings:
            assert_valid_lcs(a, b, longest_common_subsequence(a, b))


# ---------------------------------------------------------------------------
# Error and unusual-input conditions
# ---------------------------------------------------------------------------

def test_none_input_treated_as_empty():
    # The implementation's first guard is `if not a or not b`, so None
    # is handled like an empty string.
    assert longest_common_subsequence(None, 'abc') == ''
    assert longest_common_subsequence('abc', None) == ''


@pytest.mark.parametrize(
    "a, b",
    [
        (5, 'abc'),
        ('abc', 3.5),
    ],
)
def test_non_sequence_input_raises_type_error(a, b):
    with pytest.raises(TypeError):
        longest_common_subsequence(a, b)
