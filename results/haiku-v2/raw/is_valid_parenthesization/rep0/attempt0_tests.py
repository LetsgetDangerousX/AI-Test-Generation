import itertools

import pytest

from is_valid_parenthesization import is_valid_parenthesization


def reference_is_valid(parens):
    """Independent stack-based oracle used to cross-check the implementation."""
    stack = []
    for ch in parens:
        if ch == '(':
            stack.append(ch)
        else:
            if not stack:
                return False
            stack.pop()
    return not stack


# --- Spec examples -------------------------------------------------------

def test_spec_example_valid():
    assert is_valid_parenthesization('((()()))()') is True


def test_spec_example_invalid():
    assert is_valid_parenthesization(')()(') is False


# --- Normal valid cases --------------------------------------------------

@pytest.mark.parametrize(
    'parens',
    [
        '()',
        '(())',
        '()()',
        '(()())',
        '((()()))()',
        '(()(()))',
        '((((()))))',
        '()()()()',
        '(()())(())',
        '()(()())',
    ],
)
def test_balanced_strings_are_valid(parens):
    assert is_valid_parenthesization(parens) is True


# --- Normal invalid cases ------------------------------------------------

@pytest.mark.parametrize(
    'parens',
    [
        '(',
        ')',
        ')(',
        '())',
        '(()',
        '((())',
        '())(',
        '(()))(',
        '(()()',
        ')()(',
        '((',
        '))',
        '()(',
        '(()))',
        '(((',
        '))((',
        '()())(',
        '())()',
        '())(()',
    ],
)
def test_unbalanced_strings_are_invalid(parens):
    assert is_valid_parenthesization(parens) is False


# --- Edge cases ----------------------------------------------------------

def test_empty_string_is_valid():
    assert is_valid_parenthesization('') is True


@pytest.mark.parametrize('parens', ['(', ')', '((', '))'])
def test_single_or_same_direction_run_is_invalid(parens):
    assert is_valid_parenthesization(parens) is False


def test_negative_depth_midway_but_zero_at_end_is_invalid():
    # Final depth is 0, so a check only on the final count would wrongly pass.
    assert is_valid_parenthesization(')(') is False
    assert is_valid_parenthesization('())(()') is False


def test_return_to_zero_then_reopen_is_still_valid():
    # Depth touches zero several times; must not be treated as an error.
    assert is_valid_parenthesization('()()()') is True
    assert is_valid_parenthesization('(())(())') is True


def test_early_failure_not_masked_by_later_balance():
    # Negative depth occurs early; trailing parens would rebalance the count.
    assert is_valid_parenthesization('())()') is False
    assert is_valid_parenthesization('())((())') is False


def test_nesting_depth_one_below_zero_boundary():
    # Depth exactly reaches 0 at the end: boundary between valid and invalid.
    assert is_valid_parenthesization('(' * 3 + ')' * 3) is True
    assert is_valid_parenthesization('(' * 3 + ')' * 2) is False
    assert is_valid_parenthesization('(' * 3 + ')' * 4) is False


def test_single_pair_boundary():
    assert is_valid_parenthesization('()') is True
    assert is_valid_parenthesization(')(') is False


# --- Larger inputs (still fast) ------------------------------------------

def test_deep_nesting_valid():
    n = 1000
    assert is_valid_parenthesization('(' * n + ')' * n) is True


def test_deep_nesting_one_short_invalid():
    n = 1000
    assert is_valid_parenthesization('(' * n + ')' * (n - 1)) is False


def test_deep_nesting_one_extra_close_invalid():
    n = 1000
    assert is_valid_parenthesization('(' * n + ')' * (n + 1)) is False


def test_many_sequential_pairs_valid():
    assert is_valid_parenthesization('()' * 5000) is True


def test_reversed_deep_nesting_invalid():
    n = 1000
    assert is_valid_parenthesization(')' * n + '(' * n) is False


def test_long_string_with_single_misplaced_close_invalid():
    n = 2000
    s = '()' * n
    s = s[:-1] + ')' + '(' if False else '(' * n + ')' * (n - 1) + ')' + '('
    assert is_valid_parenthesization(s) is False


# --- Structural properties -----------------------------------------------

@pytest.mark.parametrize(
    'parens',
    ['()', '(())', '()()', '((()()))()', ''],
)
def test_wrapping_valid_string_keeps_it_valid(parens):
    assert is_valid_parenthesization('(' + parens + ')') is True


@pytest.mark.parametrize(
    'parens',
    ['()', '(())', '()()', '((()()))()', ''],
)
def test_concatenating_valid_strings_stays_valid(parens):
    assert is_valid_parenthesization(parens + parens) is True
    assert is_valid_parenthesization(parens + '()') is True


@pytest.mark.parametrize(
    'parens',
    ['()', '(())', '(()())'],
)
def test_reversing_valid_string_with_swapped_chars_is_valid(parens):
    mirrored = ''.join(')' if c == '(' else '(' for c in reversed(parens))
    assert is_valid_parenthesization(mirrored) is True


# --- Exhaustive cross-check against an independent oracle ----------------

@pytest.mark.parametrize('length', range(0, 11))
def test_all_strings_up_to_length_10_match_reference(length):
    for tup in itertools.product('()', repeat=length):
        s = ''.join(tup)
        expected = reference_is_valid(s)
        assert is_valid_parenthesization(s) is expected, s


def test_exhaustive_count_of_valid_strings_of_length_12():
    # Catalan number C(6) = 132 balanced strings of length 12.
    valid = [
        ''.join(tup)
        for tup in itertools.product('()', repeat=12)
        if is_valid_parenthesization(''.join(tup))
    ]
    assert len(valid) == 132
