import math
import random

import pytest

from rpn_eval import rpn_eval


# ---------------------------------------------------------------------------
# Normal cases: each operator, with operand order checked explicitly
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([3.0, 5.0, '+', 2.0, '/'], 4.0),   # spec example
        ([1.0, 2.0, '+'], 3.0),
        ([0.5, 0.25, '+'], 0.75),
        ([5.0, 3.0, '-'], 2.0),
        ([3.0, 5.0, '-'], -2.0),
        ([1.0, 2.0, '-'], -1.0),
        ([0.0, 3.0, '-'], -3.0),
        ([3.0, 4.0, '*'], 12.0),
        ([10.0, 4.0, '/'], 2.5),
        ([4.0, 10.0, '/'], 0.4),
        ([2.0, 0.5, '/'], 4.0),
    ],
)
def test_single_operator(tokens, expected):
    result = rpn_eval(tokens)
    assert isinstance(result, float)
    assert result == expected


# ---------------------------------------------------------------------------
# Multi-operator expressions and precedence encoded by stack order
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1.0, 2.0, 3.0, '+', '*'], 5.0),        # 1 * (2 + 3)
        ([2.0, 3.0, 4.0, '*', '+'], 14.0),       # 2 + (3 * 4)
        ([10.0, 2.0, 8.0, '*', '-'], -6.0),      # 10 - (2 * 8)
        ([1.0, 2.0, '+', 3.0, '*'], 9.0),        # (1 + 2) * 3
        ([8.0, 2.0, '/', 2.0, '/'], 2.0),        # (8 / 2) / 2
        ([100.0, 10.0, 2.0, '/', '/'], 20.0),    # 100 / (10 / 2)
        ([100.0, 10.0, '/', 2.0, '/'], 5.0),     # (100 / 10) / 2
        ([7.0, 2.0, '-', 3.0, '-'], 2.0),        # (7 - 2) - 3
        ([7.0, 2.0, 3.0, '-', '-'], 8.0),        # 7 - (2 - 3) = 7 - (-1)
    ],
)
def test_compound_expressions(tokens, expected):
    assert rpn_eval(tokens) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([12.0, 3.0, 2.0, '-', '/'], 12.0),     # 12 / (3 - 2)
        ([12.0, 3.0, 2.0, '/', '/'], 8.0),      # 12 / (3 / 2)
        ([2.0, 9.0, 3.0, '/', '-'], -1.0),      # 2 - (9 / 3)
        ([9.0, 3.0, 2.0, '/', '-'], 7.5),       # 9 - (3 / 2)
    ],
)
def test_three_operand_operand_order(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_long_addition_chain():
    tokens = [float(i) for i in range(1, 101)] + ['+'] * 99
    assert rpn_eval(tokens) == 5050.0


def test_long_multiplication_chain_of_ones_and_twos():
    tokens = [2.0] * 10 + ['*'] * 9
    assert rpn_eval(tokens) == 1024.0


# ---------------------------------------------------------------------------
# Edge cases: single values, signs, zero
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value", [0.0, 1.0, -1.0, 7.0, 0.5, -0.25, 1e-300, 1e300])
def test_single_literal_returned_unchanged(value):
    assert rpn_eval([value]) == value


def test_negative_operands_multiplication():
    assert rpn_eval([-3.0, 2.0, '*']) == -6.0


def test_negative_operands_subtraction():
    assert rpn_eval([-3.0, -2.0, '-']) == -1.0


def test_zero_times_value():
    assert rpn_eval([0.0, 5.0, '*']) == 0.0


def test_zero_divided_by_value():
    assert rpn_eval([0.0, 5.0, '/']) == 0.0


def test_zero_result_used_as_numerator():
    # (2 - 2) = 0 used as numerator, not divisor: 0 / 4 == 0
    assert rpn_eval([2.0, 2.0, '-', 4.0, '/']) == 0.0


# ---------------------------------------------------------------------------
# Boundary values: large magnitudes, infinities, NaN
# ---------------------------------------------------------------------------

def test_overflow_to_positive_infinity():
    assert rpn_eval([1e308, 10.0, '*']) == math.inf


def test_overflow_to_negative_infinity():
    assert rpn_eval([-1e308, 10.0, '*']) == -math.inf


def test_infinite_input_propagates():
    assert rpn_eval([math.inf, 1.0, '+']) == math.inf


def test_inf_minus_inf_is_nan():
    assert math.isnan(rpn_eval([math.inf, math.inf, '-']))


def test_nan_input_propagates():
    assert math.isnan(rpn_eval([math.nan, 1.0, '+']))


def test_large_values_subtraction_order():
    assert rpn_eval([1e20, 1.0, '-']) == 1e20 - 1.0


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_empty_token_list_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


@pytest.mark.parametrize("tokens", [['+'], ['-'], ['*'], ['/']])
def test_operator_with_empty_stack_raises(tokens):
    with pytest.raises(IndexError):
        rpn_eval(tokens)


@pytest.mark.parametrize(
    "tokens",
    [
        [1.0, '+'],
        [1.0, '-'],
        [1.0, '*'],
        [1.0, '/'],
    ],
)
def test_operator_with_one_operand_raises(tokens):
    with pytest.raises(IndexError):
        rpn_eval(tokens)


def test_too_many_operators_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, 2.0, '+', '+'])


@pytest.mark.parametrize(
    "tokens",
    [
        [1.0, 0.0, '/'],
        [0.0, 0.0, '/'],
        [-1.0, 0.0, '/'],
        [1.0, 2.0, 2.0, '-', '/'],   # divisor computes to zero
    ],
)
def test_division_by_zero_raises(tokens):
    with pytest.raises(ZeroDivisionError):
        rpn_eval(tokens)


# ---------------------------------------------------------------------------
# Behavioural properties
# ---------------------------------------------------------------------------

def test_input_list_not_mutated():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    snapshot = list(tokens)
    rpn_eval(tokens)
    assert tokens == snapshot


def test_repeated_calls_are_independent():
    tokens = [6.0, 3.0, '/']
    first = rpn_eval(tokens)
    second = rpn_eval(tokens)
    assert first == second == 2.0


def test_error_does_not_leak_into_next_call():
    with pytest.raises(IndexError):
        rpn_eval(['+'])
    assert rpn_eval([1.0, 2.0, '+']) == 3.0


# ---------------------------------------------------------------------------
# Deterministic randomized cross-check (fixed seeds)
# ---------------------------------------------------------------------------

def _generate(rng, depth):
    """Return (value, postfix_tokens) for a random expression tree.

    Uses only +, -, * on small integers so every intermediate value is
    computed by the same float operations in the same order as the RPN
    evaluator will use, making exact comparison valid.
    """
    if depth == 0 or rng.random() < 0.3:
        v = float(rng.randint(-9, 9))
        return v, [v]
    op = rng.choice(['+', '-', '*'])
    lv, lt = _generate(rng, depth - 1)
    rv, rt = _generate(rng, depth - 1)
    if op == '+':
        val = lv + rv
    elif op == '-':
        val = lv - rv
    else:
        val = lv * rv
    return val, lt + rt + [op]


@pytest.mark.parametrize("seed", range(50))
def test_random_expressions_match_reference(seed):
    rng = random.Random(seed)
    expected, tokens = _generate(rng, depth=4)
    assert rpn_eval(tokens) == expected
