import pytest
from is_valid_parenthesization import is_valid_parenthesization


# --- Spec examples -------------------------------------------------------

def test_spec_example_valid():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_invalid():
    assert is_valid_parenthesization(')()(') is False


# --- Empty and minimal inputs --------------------------------------------

def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


def test_single_open_is_invalid():
    assert is_valid_parenthesization('(') is False


def test_single_close_is_invalid():
    assert is_valid_parenthesization(')') is False


def test_single_pair_is_valid():
    assert is_valid_parenthesization('()') is True


# --- Reversed / mismatched order -----------------------------------------

@pytest.mark.parametrize("parens", [
    ')(',
    '):(',
    ')()(',
    '())(',
    '(()))(',
])
def test_close_before_open_is_invalid(parens):
    assert is_valid_parenthesization(parens) is False


# --- Balanced counts but wrongly ordered prefix --------------------------

def test_balanced_counts_but_prefix_goes_negative():
    # Same number of '(' and ')', yet depth dips below zero midway.
    assert is_valid_parenthesization('())(') is False


def test_negative_depth_then_recovers_is_invalid():
    # Depth goes -1, then back to 0 by the end; must still be False.
    assert is_valid_parenthesization(')((') is False
    assert is_valid_parenthesization('())()(') is False


# --- Unclosed opens ------------------------------------------------------

@pytest.mark.parametrize("parens", [
    '((',
    '(()',
    '(()(',
    '((()()',
    '()(',
])
def test_unclosed_opens_are_invalid(parens):
    assert is_valid_parenthesization(parens) is False


# --- Valid nested structures ---------------------------------------------

@pytest.mark.parametrize("parens", [
    '()()()',
    '(())',
    '((()))',
    '(()())',
    '((()()))()',
    '()(())()',
    '(((())))',
    '()()(())((()))',
])
def test_valid_nested_structures(parens):
    assert is_valid_parenthesization(parens) is True


# --- Invalid nested structures -------------------------------------------

@pytest.mark.parametrize("parens", [
    '(()))',
    '((())',
    '(()()',
    '())(()',
    '((())()))',
])
def test_invalid_nested_structures(parens):
    assert is_valid_parenthesization(parens) is False


# --- Depth boundary tests ------------------------------------------------

@pytest.mark.parametrize("depth", [1, 2, 5, 10, 100, 1000])
def test_deep_nesting_valid(depth):
    parens = '(' * depth + ')' * depth
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize("depth", [1, 2, 5, 10, 100, 1000])
def test_deep_nesting_one_missing_close_invalid(depth):
    parens = '(' * depth + ')' * (depth - 1)
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize("depth", [1, 2, 5, 10, 100, 1000])
def test_deep_nesting_one_extra_close_invalid(depth):
    parens = '(' * depth + ')' * (depth + 1)
    assert is_valid_parenthesization(parens) is False


def test_long_flat_sequence_valid():
    parens = '()' * 5000
    assert is_valid_parenthesization(parens) is True


def test_long_flat_sequence_with_trailing_open_invalid():
    parens = '()' * 5000 + '('
    assert is_valid_parenthesization(parens) is False


# --- Exact-zero boundary during scan -------------------------------------

def test_returns_to_zero_midway_then_continues_valid():
    assert is_valid_parenthesization('()(())') is True


def test_zero_depth_only_at_end_matters():
    # Depth hits zero at index 1, then goes to 1, then back to 0 at the end.
    assert is_valid_parenthesization('()((') is False
    assert is_valid_parenthesization('()(())') is True


# --- Return type ---------------------------------------------------------

@pytest.mark.parametrize("parens", ['', '()', '(', ')', '(())', '())('])
def test_returns_bool_type(parens):
    result = is_valid_parenthesization(parens)
    assert isinstance(result, bool)
