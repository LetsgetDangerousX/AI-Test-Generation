import pytest
from is_valid_parenthesization import is_valid_parenthesization


# --- Spec examples ---

def test_spec_example_valid():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_invalid():
    assert is_valid_parenthesization(')()(') is False


# --- Empty and trivial inputs ---

def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


def test_single_open_is_invalid():
    assert is_valid_parenthesization('(') is False


def test_single_close_is_invalid():
    assert is_valid_parenthesization(')') is False


def test_single_pair_is_valid():
    assert is_valid_parenthesization('()') is True


# --- Valid nested / sequential structures ---

@pytest.mark.parametrize("parens", [
    '()()',
    '(())',
    '((()))',
    '(()())',
    '()()()()',
    '((()()))()',
    '(()(()))',
    '((())())(())',
])
def test_valid_balanced_strings(parens):
    assert is_valid_parenthesization(parens) is True


# --- Invalid: wrong order / unbalanced ---

@pytest.mark.parametrize("parens", [
    ')(',
    ')()(',
    '(()',
    '())',
    '())(',
    '(()))(',
    '((())',
    '()))((',
    '))((',
    '(((',
    ')))',
])
def test_invalid_unbalanced_strings(parens):
    assert is_valid_parenthesization(parens) is False


# --- Boundary: prefix goes negative only at the very end ---

def test_negative_depth_at_last_char():
    # Balanced except a close that drives depth below zero at the end
    assert is_valid_parenthesization('()(' + ')') is True
    assert is_valid_parenthesization('(()' + ')') is True
    assert is_valid_parenthesization('(())' + ')') is False


def test_depth_returns_to_zero_mid_string_then_closes_negative():
    assert is_valid_parenthesization('()()())') is False


def test_early_negative_then_recovers_is_invalid():
    # Depth dips below zero early, later balance cannot fix it
    assert is_valid_parenthesization(')()()') is False
    assert is_valid_parenthesization('())()(') is False


def test_depth_never_returns_to_zero_is_invalid():
    # Ends with positive depth; must not be treated as valid
    assert is_valid_parenthesization('(()())(') is False


# --- Deep nesting boundaries ---

@pytest.mark.parametrize("depth", [1, 2, 10, 100, 1000])
def test_deep_nesting_valid(depth):
    parens = '(' * depth + ')' * depth
    assert is_valid_parenthesization(parens) is True


@pytest.mark.parametrize("depth", [1, 2, 10, 100, 1000])
def test_deep_nesting_missing_one_close_is_invalid(depth):
    parens = '(' * depth + ')' * (depth - 1)
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize("depth", [1, 2, 10, 100, 1000])
def test_deep_nesting_extra_close_is_invalid(depth):
    parens = '(' * depth + ')' * (depth + 1)
    assert is_valid_parenthesization(parens) is False


@pytest.mark.parametrize("depth", [1, 10, 500])
def test_deep_prefix_close_then_open_is_invalid(depth):
    # Close before any open at the deepest point
    parens = '(' * depth + ')' + ')' + '(' * depth
    assert is_valid_parenthesization(parens) is False


# --- Many sequential pairs ---

@pytest.mark.parametrize("count", [1, 5, 50, 500])
def test_many_sequential_pairs_valid(count):
    assert is_valid_parenthesization('()' * count) is True


@pytest.mark.parametrize("count", [1, 5, 50, 500])
def test_many_sequential_pairs_with_leading_close_invalid(count):
    assert is_valid_parenthesization(')' + '()' * count + '(') is False


# --- Return type ---

@pytest.mark.parametrize("parens", ['', '()', ')(', '(((', '(()())'])
def test_returns_bool(parens):
    result = is_valid_parenthesization(parens)
    assert isinstance(result, bool)


# --- Alternative input types ---

def test_accepts_tuple_of_chars():
    assert is_valid_parenthesization(('(', ')')) is True
    assert is_valid_parenthesization((')', '(')) is False


def test_accepts_list_of_chars():
    assert is_valid_parenthesization(['(', '(', ')', ')']) is True
    assert is_valid_parenthesization(['(', ')', ')']) is False


# --- Determinism ---

def test_repeated_calls_are_consistent():
    parens = '((()()))()'
    results = [is_valid_parenthesization(parens) for _ in range(5)]
    assert results == [True] * 5
