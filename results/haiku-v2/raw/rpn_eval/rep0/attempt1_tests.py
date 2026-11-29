import math

import pytest
from rpn_eval import rpn_eval


# ---------- Basic operations ----------

def test_example_from_spec():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_number_returned_as_is():
    assert rpn_eval([7.0]) == 7.0


def test_single_negative_number():
    assert rpn_eval([-7.5]) == -7.5


def test_single_zero():
    assert rpn_eval([0.0]) == 0.0


@pytest.mark.parametrize("a, b, expected", [
    (2.0, 3.0, 5.0),
    (0.0, 0.0, 0.0),
    (-2.0, 3.0, 1.0),
    (-2.0, -3.0, -5.0),
    (1.5, 2.25, 3.75),
])
def test_addition(a, b, expected):
    assert rpn_eval([a, b, '+']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (5.0, 3.0, 2.0),
    (3.0, 5.0, -2.0),   # order matters: a - b, not b - a
    (0.0, 4.0, -4.0),
    (-2.0, -3.0, 1.0),
    (2.5, 0.5, 2.0),
])
def test_subtraction(a, b, expected):
    assert rpn_eval([a, b, '-']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (4.0, 3.0, 12.0),
    (0.0, 9.0, 0.0),
    (-4.0, 3.0, -12.0),
    (-4.0, -3.0, 12.0),
    (0.5, 0.5, 0.25),
])
def test_multiplication(a, b, expected):
    assert rpn_eval([a, b, '*']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (10.0, 4.0, 2.5),
    (4.0, 10.0, 0.4),   # order matters: a / b, not b / a
    (-9.0, 3.0, -3.0),
    (9.0, -3.0, -3.0),
    (0.0, 5.0, 0.0),
    (1.0, 8.0, 0.125),
])
def test_division(a, b, expected):
    assert rpn_eval([a, b, '/']) == expected


# ---------- Operand order (non-commutative ops) ----------

def test_subtraction_operand_order_explicit():
    # 10 3 - must be 7, not -7
    assert rpn_eval([10.0, 3.0, '-']) == 7.0


def test_division_operand_order_explicit():
    # 12 4 / must be 3, not 0.333...
    assert rpn_eval([12.0, 4.0, '/']) == 3.0


# ---------- Chained expressions ----------

def test_chain_left_to_right_operations():
    # (2 + 3) * 4 = 20
    assert rpn_eval([2.0, 3.0, '+', 4.0, '*']) == 20.0


def test_chain_mixed_operations():
    # ((5 - 2) * (4 + 1)) / 3 = 5
    assert rpn_eval([5.0, 2.0, '-', 4.0, 1.0, '+', '*', 3.0, '/']) == 5.0


def test_nested_subtraction_order():
    # 10 2 3 - - = 10 - (2 - 3) = 11
    assert rpn_eval([10.0, 2.0, 3.0, '-', '-']) == 11.0


def test_nested_division_order():
    # 100 5 2 / / = 100 / (5 / 2) = 40
    assert rpn_eval([100.0, 5.0, 2.0, '/', '/']) == 40.0


def test_deep_stack_all_numbers_then_operators():
    # 1 2 3 4 + + + = 10
    assert rpn_eval([1.0, 2.0, 3.0, 4.0, '+', '+', '+']) == 10.0


def test_deep_stack_multiplications():
    # 1 2 3 4 5 * * * * = 120
    assert rpn_eval([1.0, 2.0, 3.0, 4.0, 5.0, '*', '*', '*', '*']) == 120.0


def test_operators_applied_to_pushed_intermediate_results():
    # 2 3 * 4 5 * + = 6 + 20 = 26
    assert rpn_eval([2.0, 3.0, '*', 4.0, 5.0, '*', '+']) == 26.0


def test_long_alternating_expression():
    # 1 + 1 + ... ten additions of 1 -> 11
    tokens = [1.0] + [1.0, '+'] * 10
    assert rpn_eval(tokens) == 11.0


def test_long_sum_of_many_numbers():
    tokens = [float(i) for i in range(1, 101)] + ['+'] * 99
    assert rpn_eval(tokens) == 5050.0


# ---------- Floating point and boundary values ----------

def test_negative_result_preserved():
    assert rpn_eval([1.0, 4.0, '-']) == -3.0


def test_zero_result_from_subtraction():
    assert rpn_eval([4.0, 4.0, '-']) == 0.0


def test_multiply_by_zero():
    assert rpn_eval([123.456, 0.0, '*']) == 0.0


def test_divide_zero_by_number():
    assert rpn_eval([0.0, 7.0, '/']) == 0.0


def test_divide_by_negative_one_flips_sign():
    assert rpn_eval([6.0, -1.0, '/']) == -6.0


def test_fractional_results_exact_in_binary():
    assert rpn_eval([0.5, 0.25, '+']) == 0.75


def test_large_magnitude_multiplication_exact_powers_of_two():
    # 2**500 * 2**500 == 2**1000 exactly in IEEE-754
    assert rpn_eval([2.0 ** 500, 2.0 ** 500, '*']) == 2.0 ** 1000


def test_small_magnitude_division():
    assert rpn_eval([1.0, 1e10, '/']) == 1e-10


def test_result_inf_on_overflow():
    assert rpn_eval([1e308, 10.0, '*']) == float('inf')


def test_negative_infinity_from_overflow():
    assert rpn_eval([-1e308, 10.0, '*']) == float('-inf')


def test_inf_input_propagates():
    assert rpn_eval([float('inf'), 1.0, '+']) == float('inf')


def test_nan_input_propagates():
    result = rpn_eval([float('nan'), 1.0, '+'])
    assert math.isnan(result)


def test_negative_zero_is_preserved_as_value():
    result = rpn_eval([-0.0])
    assert result == 0.0
    assert math.copysign(1.0, result) == -1.0


def test_return_type_is_float_for_float_inputs():
    assert isinstance(rpn_eval([1.0, 2.0, '+']), float)


# ---------- Token type handling ----------

def test_integers_fall_into_operator_branch_and_underflow_stack():
    # Plain ints are not floats, so they are treated as operators.
    # With an empty stack, the first int triggers stack.pop() on empty list.
    with pytest.raises(IndexError):
        rpn_eval([1, 2, '+'])


def test_input_list_not_mutated():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    snapshot = list(tokens)
    rpn_eval(tokens)
    assert tokens == snapshot


def test_accepts_tuple_input():
    assert rpn_eval((3.0, 5.0, '+', 2.0, '/')) == 4.0


def test_accepts_generator_input():
    gen = (t for t in [3.0, 5.0, '+', 2.0, '/'])
    assert rpn_eval(gen) == 4.0


def test_repeated_calls_are_independent():
    assert rpn_eval([1.0, 2.0, '+']) == 3.0
    assert rpn_eval([5.0, 2.0, '-']) == 3.0
    assert rpn_eval([1.0, 2.0, '+']) == 3.0


# ---------- Error conditions ----------

def test_empty_input_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


def test_operator_with_empty_stack_raises():
    with pytest.raises(IndexError):
        rpn_eval(['+'])


def test_operator_with_single_operand_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, '+'])


def test_too_few_operands_for_chain_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, 2.0, '+', '*'])


def test_leftover_operands_do_not_raise_but_return_top():
    # Stack has extra items; implementation pops the last pushed value.
    assert rpn_eval([1.0, 2.0, 3.0]) == 3.0


def test_leftover_after_operations_returns_top_only():
    # 1 2 3 + -> stack [1, 5]; returns top 5
    assert rpn_eval([1.0, 2.0, 3.0, '+']) == 5.0


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, 0.0, '/'])


def test_division_by_negative_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, -0.0, '/'])


def test_zero_divided_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([0.0, 0.0, '/'])


def test_division_by_zero_from_computed_value_raises():
    # 2 2 - -> 0.0; then 5 / 0 -> ZeroDivisionError
    with pytest.raises(ZeroDivisionError):
        rpn_eval([5.0, 2.0, 2.0, '-', '/'])


def test_unknown_operator_raises():
    with pytest.raises(KeyError):
        rpn_eval([1.0, 2.0, '%'])


def test_unknown_operator_word_raises():
    with pytest.raises(KeyError):
        rpn_eval([1.0, 2.0, 'pow'])


def test_power_operator_not_supported():
    with pytest.raises(KeyError):
        rpn_eval([2.0, 3.0, '**'])


def test_empty_string_token_raises():
    with pytest.raises(KeyError):
        rpn_eval([1.0, 2.0, ''])
