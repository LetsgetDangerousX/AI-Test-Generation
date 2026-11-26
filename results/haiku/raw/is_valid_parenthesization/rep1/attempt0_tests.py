import pytest

from is_valid_parenthesization import is_valid_parenthesization


# Spec examples
def test_spec_example_valid():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_invalid():
    assert is_valid_parenthesization(')()(') is False


# Empty and trivial cases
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


# Invalid: unbalanced counts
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


# Invalid: balanced counts but wrong order (depth goes negative mid-string)
@pytest.mark.parametrize("parens", [
    ')(',
    '())(',
    ')()(',
    '())()(',
    '(()))(()',
    '))((',
    '(a)',  # not in precondition alphabet; excluded below
])
def test_balanced_but_misordered(parens):
    if any(c not in '()' for c in parens):
        pytest.skip("outside precondition alphabet")
    assert is_valid_parenthesization(parens) is False


# Depth-dip detection: final depth is zero but an intermediate dip is negative
@pytest.mark.parametrize("parens, expected", [
    ('())(', False),
    ('()))((', False),
    ('(()))((', False),
    ('(()())())(()', False),
    ('()())(', False),
])
def test_intermediate_negative_depth(parens, expected):
    assert is_valid_parenthesization(parens) is expected


# Boundary: depth reaches exactly zero only at the end
def test_depth_zero_only_at_end_is_invalid():
    assert is_valid_parenthesization('(()') is False


def test_depth_returns_to_zero_multiple_times_is_valid():
    assert is_valid_parenthesization('()()()()()') is True


def test_deep_nesting_valid():
    n = 500
    parens = '(' * n + ')' * n
    assert is_valid_parenthesization(parens) is True


def test_deep_nesting_one_missing_close_invalid():
    n = 500
    parens = '(' * n + ')' * (n - 1)
    assert is_valid_parenthesization(parens) is False


def test_deep_nesting_one_extra_close_invalid():
    n = 500
    parens = '(' * n + ')' * (n + 1)
    assert is_valid_parenthesization(parens) is False


def test_long_alternating_valid():
    parens = '()' * 1000
    assert is_valid_parenthesization(parens) is True


def test_long_misordered_at_end_invalid():
    parens = '()' * 1000 + ')(' 
    assert is_valid_parenthesization(parens) is False


# Return type checks
def test_returns_bool_true():
    assert type(is_valid_parenthesization('()')) is bool


def test_returns_bool_false():
    assert type(is_valid_parenthesization(')(')) is bool


# Error conditions: outside precondition, behavior is unspecified; ensure
# non-string iterables of parens still behave sensibly when given lists
def test_accepts_list_of_parens():
    assert is_valid_parenthesization(['(', ')']) is True


def test_list_misordered_invalid():
    assert is_valid_parenthesization([')', '(']) is False


def test_tuple_input_valid():
    assert is_valid_parenthesization(('(', '(', ')', ')')) is True
