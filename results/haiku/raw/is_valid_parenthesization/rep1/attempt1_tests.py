import itertools

import pytest

from is_valid_parenthesization import is_valid_parenthesization


def _reference(parens):
    """Independent stack-based oracle used for exhaustive comparison."""
    stack = []
    for ch in parens:
        if ch == '(':
            stack.append(ch)
        else:
            if not stack:
                return False
            stack.pop()
    return len(stack) == 0


# Spec examples
def test_spec_example_valid():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_invalid():
    assert is_valid_parenthesization(')()(') is False


# Empty and minimal cases
def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


def test_single_open_is_invalid():
    assert is_valid_parenthesization('(') is False


def test_single_close_is_invalid():
    assert is_valid_parenthesization(')') is False


def test_simple_pair_is_valid():
    assert is_valid_parenthesization('()') is True


def test_reversed_pair_is_invalid():
    assert is_valid_parenthesization(')(') is False


# Valid nesting
@pytest.mark.parametrize("parens", [
    '()()',
    '(())',
    '((()))',
    '(()())',
    '()()()',
    '((()()))()',
    '(()(()))',
    '()(())()',
    '((((()))))',
    '(()()()())',
])
def test_valid_nesting(parens):
    assert is_valid_parenthesization(parens) is True


# Unbalanced counts: more opens than closes, or more closes than opens
@pytest.mark.parametrize("parens", [
    '(()',
    '())',
    '((())',
    '(()))',
    '(((',
    ')))',
    '()(',
    ')()',
    '(()()',
])
def test_unbalanced_counts(parens):
    assert is_valid_parenthesization(parens) is False


# Balanced counts but depth goes negative mid-string
@pytest.mark.parametrize("parens", [
    ')(',
    '())(',
    ')()(',
    '())()(',
    '(()))(()',
    '))((',
])
def test_balanced_but_misordered(parens):
    assert is_valid_parenthesization(parens) is False


# Final depth is zero but an intermediate dip is negative
@pytest.mark.parametrize("parens", [
    '())(',
    '()))((',
    '(()))((',
    '(()())())(()',
    '()())(',
])
def test_intermediate_negative_depth(parens):
    assert is_valid_parenthesization(parens) is False


# Boundary: depth returns to zero multiple times
def test_depth_returns_to_zero_multiple_times_is_valid():
    assert is_valid_parenthesization('()()()()()') is True


def test_depth_zero_only_at_end_is_invalid():
    assert is_valid_parenthesization('(()') is False


# Boundary: depth zero reached in the middle, then reopened
@pytest.mark.parametrize("parens, expected", [
    ('()(', False),
    ('()()(', False),
    ('(())(())', True),
    ('(())((()))', True),
    ('(())())', False),
])
def test_zero_depth_midway(parens, expected):
    assert is_valid_parenthesization(parens) is expected


# Depth-boundary checks: a single extra close at depth 1 must fail,
# and depth exactly 0 must not be treated as negative
def test_close_at_depth_one_is_fine_at_end():
    assert is_valid_parenthesization('(()') is False
    assert is_valid_parenthesization('(())') is True


def test_depth_zero_not_treated_as_negative():
    assert is_valid_parenthesization('()') is True
    assert is_valid_parenthesization('(())()') is True


# Deep nesting
def test_deep_nesting_valid():
    n = 500
    assert is_valid_parenthesization('(' * n + ')' * n) is True


def test_deep_nesting_one_missing_close_invalid():
    n = 500
    assert is_valid_parenthesization('(' * n + ')' * (n - 1)) is False


def test_deep_nesting_one_extra_close_invalid():
    n = 500
    assert is_valid_parenthesization('(' * n + ')' * (n + 1)) is False


def test_deep_nesting_with_dip_at_bottom_invalid():
    n = 300
    parens = '(' * n + ')' * n + ')' + '(' * 0
    assert is_valid_parenthesization(parens) is False


def test_deep_nesting_misplaced_close_invalid():
    n = 300
    parens = ')' + '(' * n + ')' * n + '('
    assert is_valid_parenthesization(parens) is False


# Long inputs
def test_long_alternating_valid():
    assert is_valid_parenthesization('()' * 1000) is True


def test_long_misordered_at_end_invalid():
    assert is_valid_parenthesization('()' * 1000 + ')(') is False


def test_long_single_leading_close_invalid():
    assert is_valid_parenthesization(')' + '()' * 1000 + '(') is False


# Exhaustive comparison against an independent oracle
@pytest.mark.parametrize("length", range(0, 11))
def test_all_strings_match_reference(length):
    for chars in itertools.product('()', repeat=length):
        s = ''.join(chars)
        assert is_valid_parenthesization(s) is _reference(s), s


# Catalan count: number of valid strings of length 2n equals Catalan(n)
@pytest.mark.parametrize("n, catalan", [
    (0, 1),
    (1, 1),
    (2, 2),
    (3, 5),
    (4, 14),
    (5, 42),
    (6, 132),
])
def test_count_of_valid_strings_is_catalan(n, catalan):
    count = 0
    for chars in itertools.product('()', repeat=2 * n):
        if is_valid_parenthesization(''.join(chars)) is True:
            count += 1
    assert count == catalan


# Return type checks
def test_returns_bool_true():
    assert type(is_valid_parenthesization('()')) is bool


def test_returns_bool_false():
    assert type(is_valid_parenthesization(')(')) is bool


def test_returns_bool_for_empty():
    assert type(is_valid_parenthesization('')) is bool


# Non-string iterables of single-character parens
def test_accepts_list_of_parens():
    assert is_valid_parenthesization(['(', ')']) is True


def test_list_misordered_invalid():
    assert is_valid_parenthesization([')', '(']) is False


def test_tuple_input_valid():
    assert is_valid_parenthesization(('(', '(', ')', ')')) is True


def test_tuple_unbalanced_invalid():
    assert is_valid_parenthesization(('(', '(', ')')) is False


def test_empty_list_is_valid():
    assert is_valid_parenthesization([]) is True


def test_generator_input_valid():
    gen = (c for c in '(()())')
    assert is_valid_parenthesization(gen) is True


def test_generator_input_invalid():
    gen = (c for c in ')(')
    assert is_valid_parenthesization(gen) is False
