import random
from collections import Counter
from fractions import Fraction

import pytest

from shunting_yard import shunting_yard


def rpn_eval(rpn):
    """Evaluate an RPN token list exactly, using Fractions to avoid float error."""
    stack = []
    for tok in rpn:
        if isinstance(tok, int):
            stack.append(Fraction(tok))
        else:
            b = stack.pop()
            a = stack.pop()
            if tok == '+':
                stack.append(a + b)
            elif tok == '-':
                stack.append(a - b)
            elif tok == '*':
                stack.append(a * b)
            elif tok == '/':
                stack.append(a / b)
            else:
                raise AssertionError(f"unexpected operator {tok!r}")
    assert len(stack) == 1, "RPN did not reduce to a single value"
    return stack[0]


# ---------------------------------------------------------------------------
# Examples from the specification
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "infix, expected",
    [
        ([10, '-', 5, '-', 2], [10, 5, '-', 2, '-']),
        ([34, '-', 12, '/', 5], [34, 12, 5, '/', '-']),
        ([4, '+', 9, '*', 9, '-', 10, '+', 13],
         [4, 9, 9, '*', '+', 10, '-', 13, '+']),
    ],
)
def test_spec_examples(infix, expected):
    assert shunting_yard(infix) == expected


# ---------------------------------------------------------------------------
# Edge cases and boundary values
# ---------------------------------------------------------------------------

def test_empty_input_returns_empty_list():
    assert shunting_yard([]) == []


@pytest.mark.parametrize("value", [0, 1, -1, 7, -7, 10**18, -(10**18)])
def test_single_operand_returned_unchanged(value):
    assert shunting_yard([value]) == [value]


def test_zero_operand_with_operator():
    assert shunting_yard([0, '*', 5]) == [0, 5, '*']


def test_negative_operands():
    assert shunting_yard([-3, '+', 4]) == [-3, 4, '+']
    assert shunting_yard([-3, '*', -4]) == [-3, -4, '*']


def test_same_value_operands():
    assert shunting_yard([0, '-', 0]) == [0, 0, '-']


# ---------------------------------------------------------------------------
# Single operator and associativity
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_single_binary_operator(op):
    assert shunting_yard([6, op, 3]) == [6, 3, op]


def test_left_associativity_subtraction():
    assert shunting_yard([1, '-', 2, '-', 3, '-', 4]) == [1, 2, '-', 3, '-', 4, '-']


def test_left_associativity_division():
    assert shunting_yard([8, '/', 4, '/', 2]) == [8, 4, '/', 2, '/']


def test_left_associativity_mixed_plus_minus():
    assert shunting_yard([1, '+', 2, '-', 3]) == [1, 2, '+', 3, '-']


def test_left_associativity_minus_then_plus():
    assert shunting_yard([1, '-', 2, '+', 3]) == [1, 2, '-', 3, '+']


def test_left_associativity_chained_multiplication():
    assert shunting_yard([1, '*', 2, '*', 3]) == [1, 2, '*', 3, '*']


# ---------------------------------------------------------------------------
# Precedence
# ---------------------------------------------------------------------------

def test_multiplication_binds_tighter_than_addition_on_right():
    assert shunting_yard([2, '+', 3, '*', 4]) == [2, 3, 4, '*', '+']


def test_multiplication_binds_tighter_than_addition_on_left():
    assert shunting_yard([2, '*', 3, '+', 4]) == [2, 3, '*', 4, '+']


def test_division_binds_tighter_than_subtraction():
    assert shunting_yard([10, '-', 6, '/', 3]) == [10, 6, 3, '/', '-']


def test_division_binds_tighter_than_subtraction_left():
    assert shunting_yard([10, '/', 2, '-', 3]) == [10, 2, '/', 3, '-']


def test_all_four_operators_mixed():
    tokens = [1, '+', 2, '*', 3, '-', 4, '/', 5]
    assert shunting_yard(tokens) == [1, 2, 3, '*', '+', 4, 5, '/', '-']


def test_multiplicative_chain_inside_additive_chain():
    tokens = [2, '*', 3, '*', 4, '+', 5, '*', 6]
    assert shunting_yard(tokens) == [2, 3, '*', 4, '*', 5, 6, '*', '+']


def test_same_precedence_pops_before_push():
    # '+' after '-' must pop '-' first (equal precedence, left-associative).
    assert shunting_yard([5, '-', 3, '+', 1, '-', 2]) == [5, 3, '-', 1, '+', 2, '-']


def test_higher_precedence_pushed_then_popped_by_lower():
    assert shunting_yard([1, '+', 2, '*', 3, '+', 4, '*', 5]) == \
        [1, 2, 3, '*', '+', 4, 5, '*', '+']


def test_higher_precedence_op_popped_by_equal_then_lower_op():
    assert shunting_yard([8, '-', 3, '*', 2, '-', 1]) == [8, 3, 2, '*', '-', 1, '-']


# ---------------------------------------------------------------------------
# Input handling and side effects
# ---------------------------------------------------------------------------

def test_input_list_not_mutated():
    tokens = [4, '+', 9, '*', 9, '-', 10, '+', 13]
    snapshot = list(tokens)
    shunting_yard(tokens)
    assert tokens == snapshot


def test_returns_new_list_object():
    tokens = [1, '+', 2]
    result = shunting_yard(tokens)
    assert result is not tokens
    assert isinstance(result, list)


def test_repeated_calls_are_independent():
    first = shunting_yard([1, '*', 2, '*', 3])
    shunting_yard([9, '+', 9, '*', 9])
    second = shunting_yard([1, '*', 2, '*', 3])
    assert first == second == [1, 2, '*', 3, '*']


def test_no_operator_state_leaks_between_calls():
    shunting_yard([1, '*', 2])
    assert shunting_yard([3, '+', 4]) == [3, 4, '+']


def test_tuple_input_accepted():
    assert shunting_yard((1, '+', 2, '*', 3)) == [1, 2, 3, '*', '+']


def test_generator_input_accepted():
    assert shunting_yard(x for x in [1, '+', 2]) == [1, 2, '+']


def test_output_preserves_token_multiset():
    tokens = [3, '+', 3, '*', 3, '-', 3, '/', 3]
    result = shunting_yard(tokens)
    assert Counter(result) == Counter(tokens)
    assert len(result) == len(tokens)


def test_output_operand_order_preserved():
    tokens = [7, '+', 1, '*', 2, '-', 9, '/', 4]
    result = shunting_yard(tokens)
    operands_in = [t for t in tokens if isinstance(t, int)]
    operands_out = [t for t in result if isinstance(t, int)]
    assert operands_in == operands_out


# ---------------------------------------------------------------------------
# Scale
# ---------------------------------------------------------------------------

def test_long_additive_chain():
    # Left-associative: each '+' pops the previous '+' before pushing,
    # so the RPN is 0 1 + 2 + 3 + ... + (n-1) +.
    n = 500
    tokens = []
    for i in range(n):
        if i:
            tokens.append('+')
        tokens.append(i)
    expected = [0]
    for i in range(1, n):
        expected += [i, '+']
    assert shunting_yard(tokens) == expected


def test_long_multiplicative_chain_with_leading_additions():
    # 1 * 2 * ... * 300 + 1 -> the '+' pops the pending '*' and then the
    # final '+' is emitted last: 1 2 * 3 * ... 300 * 1 +.
    n = 300
    tokens = []
    for i in range(n):
        if i:
            tokens.append('*')
        tokens.append(i + 1)
    tokens += ['+', 1]
    expected = [1]
    for v in range(2, n + 1):
        expected += [v, '*']
    expected += [1, '+']
    assert shunting_yard(tokens) == expected


def test_long_subtractive_chain_with_trailing_division():
    # 100 - 1 - 2 - ... - 50 / 2 -> division binds tighter, so only the
    # final operand pair is affected.
    tokens = [100]
    for i in range(1, 51):
        tokens += ['-', i]
    tokens += ['/', 2]
    expected = [100]
    for i in range(1, 50):
        expected += [i, '-']
    # The last '-' is pending when '/' arrives; '/' has higher precedence,
    # so it does not pop '-'. Result: ... 50 2 / -
    expected += [50, 2, '/', '-']
    assert shunting_yard(tokens) == expected


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_unknown_operator_with_pending_operator_raises():
    # Precondition violated: '%' is not a supported operator.
    with pytest.raises(KeyError):
        shunting_yard([1, '+', '%', 2])


# ---------------------------------------------------------------------------
# Property-style test: RPN evaluates to the same value as the infix expression
# ---------------------------------------------------------------------------

def _random_infix(rng, n_operands):
    tokens = []
    for i in range(n_operands):
        if i:
            tokens.append(rng.choice(['+', '-', '*', '/']))
        tokens.append(rng.randint(1, 9))
    return tokens


def test_rpn_value_matches_python_infix_evaluation():
    rng = random.Random(20240601)
    checked = 0
    for _ in range(300):
        n_operands = rng.randint(1, 7)
        infix = _random_infix(rng, n_operands)

        expr = ' '.join(
            f"Fraction({t})" if isinstance(t, int) else t for t in infix
        )
        try:
            expected = eval(expr, {"Fraction": Fraction})
        except ZeroDivisionError:
            continue

        rpn = shunting_yard(infix)

        assert len(rpn) == len(infix)
        assert Counter(rpn) == Counter(infix)
        assert rpn_eval(rpn) == expected
        checked += 1

    assert checked > 100
