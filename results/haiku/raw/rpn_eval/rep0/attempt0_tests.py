import math

import pytest

from rpn_eval import rpn_eval


# --- Normal cases: single operators, operand order matters ---

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([3.0, 4.0, '+'], 7.0),
        ([10.0, 4.0, '-'], 6.0),
        ([3.0, 4.0, '*'], 12.0),
        ([10.0, 4.0, '/'], 2.5),
    ],
)
def test_single_binary_operator(tokens, expected):
    assert rpn_eval(tokens) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([2.0, 7.0, '-'], -5.0),
        ([1.0, 4.0, '/'], 0.25),
        ([7.0, 2.0, '/'], 3.5),
    ],
)
def test_operand_order_is_first_then_second(tokens, expected):
    # Non-commutative operators must use the first-pushed value as the left operand.
    assert rpn_eval(tokens) == expected


def test_spec_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_literal_returns_itself():
    assert rpn_eval([1.5]) == 1.5


def test_result_is_float():
    assert isinstance(rpn_eval([3.0, 4.0, '+']), float)


# --- Chained expressions ---

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([5.0, 1.0, 2.0, '+', '*'], 15.0),
        ([2.0, 3.0, '+', 4.0, '*', 5.0, '-'], 15.0),
        ([8.0, 2.0, 2.0, '/', '/'], 8.0),
        ([10.0, 3.0, 2.0, '-', '-'], 9.0),
        ([1.0, 2.0, 3.0, '*', '+'], 7.0),
        ([9.0, 3.0, '/', 2.0, '-'], 1.0),
    ],
)
def test_chained_expressions(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_long_chain_of_additions():
    tokens = [1.0] * 1000 + ['+'] * 999
    assert rpn_eval(tokens) == 1000.0


def test_long_chain_of_subtractions_is_right_nested():
    # 1000 - (1 - (1 - ... )) with 999 nested subtractions of ones -> 1000 - 1 pushed,
    # computed as: push 1000, push 999 ones, then 999 '-' operators.
    # Left-to-right stack evaluation: 1000 - (1 - (1 - ... - 1)) = 1000 - 1 + 1 ... verified below.
    tokens = [1000.0] + [1.0] * 999 + ['-'] * 999
    # Each '-' pops the most recent value as a and the earlier one as b, producing b - a.
    # Simulate independently to get the expected value.
    stack = []
    for t in tokens:
        if isinstance(t, float):
            stack.append(t)
        else:
            a = stack.pop()
            b = stack.pop()
            stack.append(b - a)
    assert rpn_eval(tokens) == stack.pop()


# --- Signs, zero, and special float values ---

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([-3.0, -4.0, '*'], 12.0),
        ([-3.0, 4.0, '+'], 1.0),
        ([-3.0, 4.0, '-'], -7.0),
        ([0.0, 5.0, '*'], 0.0),
        ([0.0, 5.0, '+'], 5.0),
        ([5.0, 0.0, '-'], 5.0),
        ([0.0, 5.0, '/'], 0.0),
    ],
)
def test_signs_and_zero(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_float_precision_uses_ieee_addition():
    assert rpn_eval([0.1, 0.2, '+']) == pytest.approx(0.3)
    assert rpn_eval([0.1, 0.2, '+']) != 0.3  # confirms real float arithmetic


def test_overflow_to_positive_infinity():
    assert math.isinf(rpn_eval([1e308, 10.0, '*']))
    assert rpn_eval([1e308, 10.0, '*']) > 0


def test_overflow_to_negative_infinity():
    result = rpn_eval([-1e308, 10.0, '*'])
    assert math.isinf(result)
    assert result < 0


def test_addition_overflow_to_infinity():
    assert math.isinf(rpn_eval([1e308, 1e308, '+']))


# --- Error conditions ---

@pytest.mark.parametrize(
    "tokens",
    [
        [1.0, 0.0, '/'],
        [5.0, 0.0, '/'],
        [0.0, 0.0, '/'],
        [1.0, 2.0, '/', 0.0, '/'],
    ],
)
def test_division_by_zero_raises(tokens):
    with pytest.raises(ZeroDivisionError):
        rpn_eval(tokens)


def test_empty_input_raises_index_error():
    with pytest.raises(IndexError):
        rpn_eval([])


@pytest.mark.parametrize(
    "tokens",
    [
        ['+'],
        ['*'],
        [1.0, '+'],
        [1.0, '-'],
        [1.0, 2.0, '+', '-'],
    ],
)
def test_operator_with_insufficient_operands_raises(tokens):
    with pytest.raises(IndexError):
        rpn_eval(tokens)


# --- Input handling and behavior ---

def test_input_list_is_not_mutated():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    snapshot = list(tokens)
    rpn_eval(tokens)
    assert tokens == snapshot


def test_accepts_tuple_input():
    assert rpn_eval((3.0, 4.0, '+')) == 7.0


def test_accepts_generator_input():
    def gen():
        yield 6.0
        yield 3.0
        yield '/'

    assert rpn_eval(gen()) == 2.0


def test_repeated_calls_are_consistent():
    tokens = [2.0, 3.0, '+', 4.0, '*']
    results = [rpn_eval(tokens) for _ in range(50)]
    assert results == [20.0] * 50


def test_independent_calls_do_not_share_state():
    assert rpn_eval([1.0, 2.0, '+']) == 3.0
    assert rpn_eval([10.0, 2.0, '/']) == 5.0
    assert rpn_eval([1.0, 2.0, '+']) == 3.0
