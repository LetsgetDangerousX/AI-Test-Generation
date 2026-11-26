import math
import pytest
from rpn_eval import rpn_eval


# ---------- Basic arithmetic ----------

def test_spec_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_number_returned():
    assert rpn_eval([7.0]) == 7.0


def test_single_negative_number():
    assert rpn_eval([-7.0]) == -7.0


def test_single_zero():
    assert rpn_eval([0.0]) == 0.0


@pytest.mark.parametrize("a, b, expected", [
    (2.0, 3.0, 5.0),
    (0.0, 0.0, 0.0),
    (-2.0, 3.0, 1.0),
    (-2.0, -3.0, -5.0),
    (2.5, 0.25, 2.75),
])
def test_addition(a, b, expected):
    assert rpn_eval([a, b, '+']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (5.0, 3.0, 2.0),
    (3.0, 5.0, -2.0),
    (-5.0, -3.0, -2.0),
    (5.0, -3.0, 8.0),
    (0.0, 4.0, -4.0),
    (2.5, 0.5, 2.0),
])
def test_subtraction_order(a, b, expected):
    # a is pushed first, so result must be a - b
    assert rpn_eval([a, b, '-']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (2.0, 3.0, 6.0),
    (-2.0, 3.0, -6.0),
    (-2.0, -3.0, 6.0),
    (0.0, 9.0, 0.0),
    (1.5, 4.0, 6.0),
])
def test_multiplication(a, b, expected):
    assert rpn_eval([a, b, '*']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (6.0, 3.0, 2.0),
    (3.0, 6.0, 0.5),
    (-6.0, 3.0, -2.0),
    (-6.0, -3.0, 2.0),
    (1.0, 4.0, 0.25),
])
def test_division_order(a, b, expected):
    # a is pushed first, so result must be a / b
    assert rpn_eval([a, b, '/']) == expected


def test_division_returns_float_non_truncated():
    result = rpn_eval([7.0, 2.0, '/'])
    assert result == 3.5
    assert isinstance(result, float)


def test_result_type_is_float():
    assert isinstance(rpn_eval([1.0, 2.0, '+']), float)


# ---------- Operand order (non-commutative ops) ----------

def test_subtraction_is_not_commutative():
    assert rpn_eval([10.0, 4.0, '-']) == 6.0
    assert rpn_eval([4.0, 10.0, '-']) == -6.0


def test_division_is_not_commutative():
    assert rpn_eval([12.0, 4.0, '/']) == 3.0
    assert rpn_eval([4.0, 12.0, '/']) == pytest.approx(1.0 / 3.0)


# ---------- Multi-step expressions ----------

def test_classic_expression():
    # (5 + 1) * 2 - 4 / 2 = 10
    assert rpn_eval([5.0, 1.0, '+', 2.0, '*', 4.0, 2.0, '/', '-']) == 10.0


def test_nested_subtraction_order():
    # ((10 - 2) - 3) = 5
    assert rpn_eval([10.0, 2.0, '-', 3.0, '-']) == 5.0


def test_right_nested_subtraction_order():
    # 10 - (2 - 3) = 11
    assert rpn_eval([10.0, 2.0, 3.0, '-', '-']) == 11.0


def test_right_nested_division_order():
    # 12 / (6 / 2) = 4
    assert rpn_eval([12.0, 6.0, 2.0, '/', '/']) == 4.0


def test_left_nested_division_order():
    # (12 / 6) / 2 = 1
    assert rpn_eval([12.0, 6.0, '/', 2.0, '/']) == 1.0


def test_deep_expression_left_chain():
    # 1 + 2 + 3 + 4 + 5 = 15
    tokens = [1.0, 2.0, '+', 3.0, '+', 4.0, '+', 5.0, '+']
    assert rpn_eval(tokens) == 15.0


def test_deep_expression_right_chain_subtraction():
    # 1 - (2 - (3 - (4 - 5))) = 1 - (2 - (3 - (-1))) = 1 - (2 - 4) = 3
    tokens = [1.0, 2.0, 3.0, 4.0, 5.0, '-', '-', '-', '-']
    assert rpn_eval(tokens) == 3.0


def test_operator_applied_to_intermediate_results():
    # (2 * 3) - (8 / 4) = 4
    assert rpn_eval([2.0, 3.0, '*', 8.0, 4.0, '/', '-']) == 4.0


def test_all_four_operators_sequence():
    # ((1 + 2) * 3 - 4) / 5 = 1
    assert rpn_eval([1.0, 2.0, '+', 3.0, '*', 4.0, '-', 5.0, '/']) == 1.0


def test_mixed_signs_expression():
    # (-3 * -4) + (-10 / 5) = 12 - 2 = 10
    assert rpn_eval([-3.0, -4.0, '*', -10.0, 5.0, '/', '+']) == 10.0


def test_long_expression_many_tokens():
    tokens = []
    for i in range(1, 101):
        tokens.append(float(i))
    # Sum 1..100 using 99 additions
    tokens.extend(['+'] * 99)
    assert rpn_eval(tokens) == 5050.0


# ---------- Boundary and numeric edge cases ----------

def test_zero_operands_addition():
    assert rpn_eval([0.0, 0.0, '+']) == 0.0


def test_multiply_by_zero_gives_zero():
    assert rpn_eval([12345.0, 0.0, '*']) == 0.0


def test_zero_divided_by_number_is_zero():
    assert rpn_eval([0.0, 7.0, '/']) == 0.0


def test_negative_zero_preserved_in_sign_calc():
    result = rpn_eval([0.0, 5.0, '*'])
    assert result == 0.0


def test_large_values_addition():
    assert rpn_eval([1e308, 1e308, '+']) == math.inf


def test_very_small_values():
    assert rpn_eval([1e-300, 1e-300, '+']) == pytest.approx(2e-300)


def test_fractional_precision():
    assert rpn_eval([0.1, 0.2, '+']) == pytest.approx(0.3)


def test_integer_valued_float_division():
    assert rpn_eval([1.0, 8.0, '/']) == 0.125


def test_subtraction_yielding_negative():
    assert rpn_eval([1.0, 9.0, '-']) == -8.0


def test_division_producing_negative_fraction():
    assert rpn_eval([-1.0, 4.0, '/']) == -0.25


# ---------- Infinity and NaN behaviour ----------

def test_infinity_operand_addition():
    assert rpn_eval([math.inf, 1.0, '+']) == math.inf


def test_negative_infinity_subtraction():
    assert rpn_eval([-math.inf, 1.0, '-']) == -math.inf


def test_nan_propagates_through_addition():
    result = rpn_eval([math.nan, 1.0, '+'])
    assert math.isnan(result)


def test_nan_propagates_through_multiplication():
    result = rpn_eval([math.nan, 2.0, '*'])
    assert math.isnan(result)


# ---------- Error conditions ----------

def test_empty_input_raises_index_error():
    with pytest.raises(IndexError):
        rpn_eval([])


def test_operator_with_no_operands_raises():
    with pytest.raises(IndexError):
        rpn_eval(['+'])


def test_operator_with_one_operand_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, '+'])


def test_too_few_operands_for_second_operator_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, 2.0, '+', '*'])


@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_each_operator_empty_stack_raises(op):
    with pytest.raises(IndexError):
        rpn_eval([op])


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, 0.0, '/'])


def test_division_by_zero_from_computed_value_raises():
    # (2 - 2) is zero, dividing by it must raise
    with pytest.raises(ZeroDivisionError):
        rpn_eval([5.0, 2.0, 2.0, '-', '/'])


def test_negative_zero_divisor_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, -0.0, '/'])


# ---------- Input handling ----------

def test_tokens_as_tuple():
    assert rpn_eval((3.0, 4.0, '+')) == 7.0


def test_tokens_as_generator():
    def gen():
        yield 3.0
        yield 4.0
        yield '*'
    assert rpn_eval(gen()) == 12.0


def test_input_list_not_mutated():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    snapshot = list(tokens)
    rpn_eval(tokens)
    assert tokens == snapshot


def test_repeated_calls_independent():
    tokens = [2.0, 3.0, '*']
    assert rpn_eval(tokens) == 6.0
    assert rpn_eval(tokens) == 6.0


def test_stack_state_not_shared_between_calls():
    rpn_eval([1.0, 2.0, '+'])
    assert rpn_eval([5.0]) == 5.0


def test_leftover_values_ignored_returns_top():
    # Implementation returns the top of stack after processing; the
    # value on top after the final token is the result.
    assert rpn_eval([1.0, 2.0, 9.0]) == 9.0
