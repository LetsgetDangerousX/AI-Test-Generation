import math

import pytest

from rpn_eval import rpn_eval


# --- Normal cases: single values and simple operations -----------------------

@pytest.mark.parametrize("tokens, expected", [
    ([1.0], 1.0),
    ([-7.5], -7.5),
    ([0.0], 0.0),
    ([1.0, 2.0, '+'], 3.0),
    ([0.5, 0.25, '+'], 0.75),
    ([-2.0, 5.0, '+'], 3.0),
    ([5.0, 2.0, '-'], 3.0),
    ([2.0, 5.0, '-'], -3.0),
    ([3.0, 4.0, '*'], 12.0),
    ([-2.0, -3.0, '*'], 6.0),
    ([10.0, 4.0, '/'], 2.5),
    ([4.0, 10.0, '/'], 0.4),
    ([-6.0, 3.0, '/'], -2.0),
    ([1.0, 3.0, '/'], 1.0 / 3.0),
])
def test_single_binary_operation(tokens, expected):
    assert rpn_eval(tokens) == expected


# --- Operand order: non-commutative ops must respect a-then-b ordering --------

@pytest.mark.parametrize("a, b, op, expected", [
    (7.0, 2.0, '-', 5.0),
    (2.0, 7.0, '-', -5.0),
    (7.0, 2.0, '/', 3.5),
    (2.0, 7.0, '/', 2.0 / 7.0),
])
def test_operand_order_for_noncommutative_ops(a, b, op, expected):
    assert rpn_eval([a, b, op]) == expected


# --- Documented example and multi-step expressions ---------------------------

def test_docstring_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


@pytest.mark.parametrize("tokens, expected", [
    # 2 - 3 - 4
    ([2.0, 3.0, '-', 4.0, '-'], -5.0),
    # 8 / 2 / 2
    ([8.0, 2.0, '/', 2.0, '/'], 2.0),
    # (1 - 2) * 3
    ([1.0, 2.0, '-', 3.0, '*'], -3.0),
    # 1 + 2 * 3
    ([1.0, 2.0, 3.0, '*', '+'], 7.0),
    # 5 + (1 + 2) * 4 - 3
    ([5.0, 1.0, 2.0, '+', 4.0, '*', '+', 3.0, '-'], 14.0),
    # (9 / 3) * (3 - 1)
    ([9.0, 3.0, '/', 3.0, 1.0, '-', '*'], 6.0),
    # ((1 + 2) * (3 + 4)) / (5 - 2)
    ([1.0, 2.0, '+', 3.0, 4.0, '+', '*', 5.0, 2.0, '-', '/'], 7.0),
])
def test_multi_step_expressions(tokens, expected):
    assert rpn_eval(tokens) == expected


# --- Result is the stack top when extra values remain ------------------------

def test_returns_top_of_stack_when_extra_values_remain():
    # Unconsumed operands stay on the stack; the top value is returned.
    assert rpn_eval([1.0, 2.0]) == 2.0
    assert rpn_eval([1.0, 2.0, 3.0, '+']) == 5.0


# --- Signs and zero ----------------------------------------------------------

def test_negative_zero_from_multiplication_keeps_sign():
    result = rpn_eval([0.0, -1.0, '*'])
    assert result == 0.0
    assert math.copysign(1.0, result) == -1.0


def test_zero_minus_zero_is_positive_zero():
    result = rpn_eval([0.0, 0.0, '-'])
    assert result == 0.0
    assert math.copysign(1.0, result) == 1.0


def test_subtracting_negative_adds():
    assert rpn_eval([3.0, -4.0, '-']) == 7.0


def test_multiplying_by_zero_gives_zero():
    assert rpn_eval([123.5, 0.0, '*']) == 0.0


# --- Boundary and special float values ---------------------------------------

def test_overflow_to_infinity():
    assert math.isinf(rpn_eval([1e308, 10.0, '*']))


def test_infinity_propagates_through_addition():
    assert rpn_eval([float('inf'), 1.0, '+']) == float('inf')


def test_infinity_minus_infinity_is_nan():
    assert math.isnan(rpn_eval([float('inf'), float('inf'), '-']))


def test_nan_propagates():
    assert math.isnan(rpn_eval([float('nan'), 1.0, '+']))


def test_underflow_to_zero():
    assert rpn_eval([5e-324, 2.0, '/']) == 0.0


def test_large_and_small_magnitudes_exact():
    assert rpn_eval([2.0 ** 52, 1.0, '+']) == 2.0 ** 52 + 1.0
    assert rpn_eval([1.0, 1024.0, '/']) == 1.0 / 1024.0


# --- Stack depth -------------------------------------------------------------

def test_deep_stack_summation():
    tokens = [1.0] * 1000 + ['+'] * 999
    assert rpn_eval(tokens) == 1000.0


def test_deep_stack_product_of_ones_and_twos():
    tokens = [2.0] * 10 + ['*'] * 9
    assert rpn_eval(tokens) == 2.0 ** 10


# --- Input handling ----------------------------------------------------------

def test_input_list_is_not_mutated():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    snapshot = list(tokens)
    rpn_eval(tokens)
    assert tokens == snapshot


def test_repeated_calls_are_independent():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    first = rpn_eval(tokens)
    second = rpn_eval(tokens)
    assert first == second == 4.0


def test_tuple_input_is_accepted():
    assert rpn_eval((1.0, 2.0, '+')) == 3.0


def test_generator_input_is_accepted():
    assert rpn_eval(iter([6.0, 3.0, '/'])) == 2.0


# --- Error conditions --------------------------------------------------------

def test_empty_input_raises_index_error():
    with pytest.raises(IndexError):
        rpn_eval([])


@pytest.mark.parametrize("tokens", [
    ['+'],
    ['-'],
    ['*'],
    ['/'],
    [1.0, '+'],
    [1.0, '*'],
    [1.0, '/'],
    [1.0, 2.0, '+', '+'],
    [1.0, 2.0, '*', '-'],
])
def test_operator_with_too_few_operands_raises_index_error(tokens):
    with pytest.raises(IndexError):
        rpn_eval(tokens)


@pytest.mark.parametrize("tokens", [
    [1.0, 0.0, '/'],
    [-1.0, 0.0, '/'],
    [0.0, 0.0, '/'],
    [2.0, 3.0, 0.0, '/', '+', 0.0, '/'],
])
def test_division_by_zero_raises(tokens):
    with pytest.raises(ZeroDivisionError):
        rpn_eval(tokens)


@pytest.mark.parametrize("tokens", [
    [1.0, 2.0, '%'],
    [1.0, 2.0, '**'],
    [1.0, 2.0, 'x'],
])
def test_unknown_operator_raises_key_error(tokens):
    with pytest.raises(KeyError):
        rpn_eval(tokens)
