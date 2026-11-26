import pytest
from is_valid_parenthesization import is_valid_parenthesization


# --- Spec examples ---

def test_spec_example_valid_nested():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_invalid_starts_with_close():
    assert is_valid_parenthesization(')()(') is False


# --- Empty and trivial inputs ---

def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


def test_single_open_is_invalid():
    assert is_valid_parenthesization('(') is False


def test_single_close_is_invalid():
    assert is_valid_parenthesization(')') is False


def test_one_pair_is_valid():
    assert is_valid_parenthesization('()') is True


def test_reversed_pair_is_invalid():
    assert is_valid_parenthesization(')(') is False


# --- Valid balanced inputs ---

@pytest.mark.parametrize("parens", [
    '()()',
    '(())',
    '((()))',
    '(()())',
    '()()()',
    '((()()))()',
    '(()(()))',
    '()(())()',
])
def test_valid_balanced_strings(parens):
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize("depth", [1, 2, 5, 10, 100, 1000])
def test_deep_nesting_valid(depth):
    parens = '(' * depth + ')' * depth
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize("n", [1, 2, 10, 500])
def test_many_sequential_pairs_valid(n):
    assert is_valid_parenthesization('()' * n) is True


# --- Invalid: unbalanced counts ---

@pytest.mark.parametrize("parens", [
    '(()',
    '((())',
    '(()()',
    '((((',
    '()(',
    '(()())(',
])
def test_missing_close_is_invalid(parens):
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize("parens", [
    '())',
    '()))',
    '(()))',
    ')',
    '))',
    '()()) ',
])
def test_extra_close_is_invalid(parens):
    assert is_valid_parenthesization(parens) is False


# --- Invalid: prefix goes negative even though totals match ---

@pytest.mark.parametrize("parens", [
    ')(',
    '())(',
    ')()(',
    '())()(',
    '))((',
    '()))((',
])
def test_prefix_goes_negative_but_totals_balanced(parens):
    assert is_valid_parenthesization(parens) is False


def test_negative_only_at_end_not_middle():
    # Depth returns to zero mid-string then dips below at the end.
    assert is_valid_parenthesization('(())())') is False


def test_close_dips_below_zero_after_valid_prefix():
    assert is_valid_parenthesization('(()())))(') is False


# --- Boundary: depth reaches exactly zero repeatedly ---

def test_depth_returns_to_zero_multiple_times():
    assert is_valid_parenthesization('()()()()') is True


def test_depth_zero_then_reopen_then_close():
    assert is_valid_parenthesization('()(()())') is True


def test_zero_depth_boundary_not_treated_as_negative():
    # First close brings depth to exactly 0, must not be rejected.
    assert is_valid_parenthesization('()') is True


def test_negative_boundary_at_first_close_after_open():
    # depth goes 0 -> 1 -> 0 -> -1 on the third char.
    assert is_valid_parenthesization('())') is False


# --- Order sensitivity (catches count-only implementations) ---

@pytest.mark.parametrize("parens", [
    ')(',
    ')))(((',
    ')((()))(',
])
def test_same_counts_wrong_order_is_invalid(parens):
    assert is_valid_parenthesization(parens) is False


def test_same_counts_correct_order_is_valid():
    assert is_valid_parenthesization('(' * 3 + ')' * 3) is True


# --- Return type ---

@pytest.mark.parametrize("parens", ['()', '(', '', ')('])
def test_returns_bool_type(parens):
    result = is_valid_parenthesization(parens)
    assert isinstance(result, bool)


# --- Non-string-like iterables of parens (precondition permits any iterable of chars) ---

def test_list_of_parens_valid():
    assert is_valid_parenthesization(['(', ')', '(', '(', ')', ')']) is True


def test_list_of_parens_invalid():
    assert is_valid_parenthesization([')', '(']) is False


def test_tuple_of_parens_valid():
    assert is_valid_parenthesization(('(', ')')) is True


def test_generator_of_parens():
    gen = (c for c in '(())')
    assert is_valid_parenthesization(gen) is True


# --- Long input performance / correctness ---

def test_long_valid_input_completes_quickly():
    parens = '()' * 100000
    assert is_valid_parenthesization(parens) is True


def test_long_invalid_input_detected_early_and_correct():
    parens = ')' + '()' * 100000
    assert is_valid_parenthesization(parens) is False
