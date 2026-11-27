import itertools

import pytest

from is_valid_parenthesization import is_valid_parenthesization


def reference_is_valid(s):
    """Independent stack-based reference used to cross-check the implementation."""
    stack = []
    for c in s:
        if c == '(':
            stack.append(c)
        elif not stack:
            return False
        else:
            stack.pop()
    return not stack


# --- Specification examples ---

def test_spec_example_balanced_returns_true():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_unbalanced_returns_false():
    assert is_valid_parenthesization(')()(') is False


# --- Empty and minimal inputs ---

def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


@pytest.mark.parametrize("s", ["(", ")"])
def test_single_paren_is_invalid(s):
    assert is_valid_parenthesization(s) is False


def test_minimal_balanced_pair():
    assert is_valid_parenthesization('()') is True


def test_minimal_reversed_pair_is_invalid():
    assert is_valid_parenthesization(')(') is False


# --- Known valid strings ---

@pytest.mark.parametrize("s", [
    "()",
    "(())",
    "()()()",
    "((()))",
    "(()())",
    "()(())()",
    "((()()))()",
    "(()())(())",
])
def test_balanced_strings_return_true(s):
    assert is_valid_parenthesization(s) is True


# --- Known invalid strings ---

@pytest.mark.parametrize("s", [
    "(",
    ")",
    "((",
    "))",
    "(()",
    "())",
    "((())",
    "(()))(",
    ")(",
    "())(",
    ")))(((",
    "())()",          # depth goes negative early, then recovers to 0
    "())()()()",      # negative early, balanced-looking tail
    ")()(",
])
def test_unbalanced_strings_return_false(s):
    assert is_valid_parenthesization(s) is False


# --- Order matters: same counts, different arrangement ---

@pytest.mark.parametrize("s, expected", [
    ("()()", True),
    (")(()", False),
    ("(()(", False),
    ("())(", False),
    ("()))((", False),
    ("(())", True),
    (")())(", False),
])
def test_order_sensitivity(s, expected):
    assert is_valid_parenthesization(s) is expected


# --- Early termination: prefix goes negative before the end ---

def test_negative_prefix_with_zero_final_depth_is_false():
    # Final depth is 0, but the prefix ")(" dips below zero.
    assert is_valid_parenthesization(')(') is False


def test_negative_in_middle_of_otherwise_valid_string():
    assert is_valid_parenthesization('(()))(()') is False


def test_negative_at_very_end_after_valid_prefix():
    assert is_valid_parenthesization('()())') is False


# --- Boundary and large-depth inputs ---

@pytest.mark.parametrize("depth", [1, 2, 10, 100, 1000])
def test_nested_balanced_at_depth(depth):
    s = '(' * depth + ')' * depth
    assert is_valid_parenthesization(s) is True


@pytest.mark.parametrize("depth", [1, 2, 10, 100, 1000])
def test_nested_with_one_missing_close_is_false(depth):
    s = '(' * depth + ')' * (depth - 1)
    assert is_valid_parenthesization(s) is False


@pytest.mark.parametrize("depth", [1, 2, 10, 100, 1000])
def test_nested_with_one_extra_close_is_false(depth):
    s = '(' * depth + ')' * (depth + 1)
    assert is_valid_parenthesization(s) is False


def test_long_balanced_sequence_of_pairs():
    s = '()' * 5000
    assert is_valid_parenthesization(s) is True


def test_long_all_open_is_false():
    assert is_valid_parenthesization('(' * 50000) is False


def test_long_all_close_is_false():
    assert is_valid_parenthesization(')' * 50000) is False


def test_long_balanced_with_negative_dip_at_end_is_false():
    s = '(' * 20000 + ')' * 20000 + ')' + '(' * 1
    # Depth becomes negative at the first extra ')', so result must be False.
    assert is_valid_parenthesization(s) is False


def test_return_type_is_bool_for_true_case():
    assert type(is_valid_parenthesization('()')) is bool


def test_return_type_is_bool_for_false_case():
    assert type(is_valid_parenthesization(')(')) is bool


# --- Exhaustive cross-check against an independent reference ---

@pytest.mark.parametrize("n", list(range(0, 11)))
def test_all_strings_of_length_n_match_reference(n):
    # Enumerates every string over '()' of length n (2^n strings).
    for combo in itertools.product('()', repeat=n):
        s = ''.join(combo)
        expected = reference_is_valid(s)
        actual = is_valid_parenthesization(s)
        assert actual is expected, f"mismatch for {s!r}: got {actual}, expected {expected}"
