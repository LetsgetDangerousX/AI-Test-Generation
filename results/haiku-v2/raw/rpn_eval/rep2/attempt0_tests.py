import math
import pytest
from rpn_eval import rpn_eval


# ---------- Normal cases ----------

def test_spec_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_number():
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
    (1.5, 2.25, 3.75),
])
def test_addition(a, b, expected):
    assert rpn_eval([a, b, '+']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (10.0, 3.0, 7.0),
    (3.0, 10.0, -7.0),
    (5.0, 5.0, 0.0),
    (-2.0, -3.0, 1.0),
    (0.5, 0.25, 0.25),
])
def test_subtraction(a, b, expected):
    assert rpn_eval([a, b, '-']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (4.0, 3.0, 12.0),
    (3.0, 4.0, 12.0),
    (-4.0, 3.0, -12.0),
    (-4.0, -3.0, 12.0),
    (0.0, 99.0, 0.0),
])
def test_multiplication(a, b, expected):
    assert rpn_eval([a, b, '*']) == expected


@pytest.mark.parametrize("a, b, expected", [
    (12.0, 4.0, 3.0),
    (4.0, 12.0, 0.3333333333333333),
    (-12.0, 4.0, -3.0),
    (-12.0, -4.0, 3.0),
    (0.0, 5.0, 0.0),
])
def test_division(a, b, expected):
    assert rpn_eval([a, b, '/']) == pytest.approx(expected, rel=1e-12, abs=1e-15)


# ---------- Operand order (non-commutative ops must be a-then-b) ----------

def test_subtraction_order_is_first_minus_second():
    # 10 5 - must be 5, not -5
    assert rpn_eval([10.0, 5.0, '-']) == 5.0


def test_division_order_is_first_over_second():
    # 20 4 / must be 5, not 0.2
    assert rpn_eval([20.0, 4.0, '/']) == 5.0


def test_subtraction_order_with_larger_second_operand():
    assert rpn_eval([2.0, 9.0, '-']) == -7.0


def test_division_order_with_fraction_result():
    assert rpn_eval([3.0, 4.0, '/']) == pytest.approx(0.75)


# ---------- Multi-step expressions ----------

def test_spec_style_chain_multiplication_then_addition():
    # (2 + 3) * 4 = 20
    assert rpn_eval([2.0, 3.0, '+', 4.0, '*']) == 20.0


def test_addition_then_multiplication_without_parentheses():
    # 2 3 4 * + = 2 + 12 = 14
    assert rpn_eval([2.0, 3.0, 4.0, '*', '+']) == 14.0


def test_nested_subtraction_order():
    # 10 2 3 - - = 10 - (2 - 3) = 11
    assert rpn_eval([10.0, 2.0, 3.0, '-', '-']) == 11.0


def test_nested_division_order():
    # 100 5 2 / / = 100 / (5 / 2) = 40
    assert rpn_eval([100.0, 5.0, 2.0, '/', '/']) == 40.0


def test_left_associative_chain_subtraction():
    # 10 2 - 3 - = (10 - 2) - 3 = 5
    assert rpn_eval([10.0, 2.0, '-', 3.0, '-']) == 5.0


def test_long_sum_of_many_numbers():
    tokens = [float(i) for i in range(1, 101)] + ['+'] * 99
    assert rpn_eval(tokens) == 5050.0


def test_long_chain_of_operations_deterministic():
    # ((((1+2)*3)-4)/5) = 1.0
    assert rpn_eval([1.0, 2.0, '+', 3.0, '*', 4.0, '-', 5.0, '/']) == 1.0


def test_operands_with_intermediate_negatives():
    # (-3 * -4) - (-5 + 1) = 12 - (-4) = 16
    assert rpn_eval([-3.0, -4.0, '*', -5.0, 1.0, '+', '-']) == 16.0


def test_evaluation_does_not_mutate_input_list():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    snapshot = list(tokens)
    rpn_eval(tokens)
    assert tokens == snapshot


def test_accepts_tuple_input():
    assert rpn_eval((3.0, 5.0, '+', 2.0, '/')) == 4.0


def test_repeated_calls_are_independent():
    tokens = [6.0, 3.0, '/']
    assert rpn_eval(tokens) == 2.0
    assert rpn_eval(tokens) == 2.0


# ---------- Boundary and numeric edge cases ----------

def test_zero_times_anything_is_zero():
    assert rpn_eval([0.0, -1e300, '*']) == 0.0


def test_negative_zero_result_compares_equal_to_zero():
    assert rpn_eval([-0.0]) == 0.0


def test_large_magnitude_multiplication():
    assert rpn_eval([1e200, 1e100, '*']) == pytest.approx(1e300, rel=1e-12)


def test_small_magnitude_division():
    assert rpn_eval([1.0, 1e10, '/']) == pytest.approx(1e-10, rel=1e-12)


def test_subtracting_equal_values_gives_zero():
    assert rpn_eval([123.456, 123.456, '-']) == 0.0


def test_result_is_float_type():
    result = rpn_eval([3.0, 5.0, '+'])
    assert isinstance(result, float)


def test_result_is_float_for_division():
    result = rpn_eval([1.0, 2.0, '/'])
    assert isinstance(result, float)
    assert result == 0.5


def test_infinity_propagates_from_large_multiplication():
    result = rpn_eval([1e308, 10.0, '*'])
    assert math.isinf(result) and result > 0


def test_infinity_input_addition():
    assert rpn_eval([math.inf, 1.0, '+']) == math.inf


def test_negative_infinity_input_subtraction():
    assert rpn_eval([-math.inf, 1.0, '-']) == -math.inf


def test_nan_propagates():
    result = rpn_eval([math.nan, 1.0, '+'])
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


def test_too_few_operands_for_chain_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, 2.0, '+', '*'])


@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_each_operator_requires_two_operands(op):
    with pytest.raises(IndexError):
        rpn_eval([1.0, op])


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, 0.0, '/'])


def test_division_by_negative_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, -0.0, '/'])


def test_division_by_zero_from_computed_expression_raises():
    # (2 - 2) is 0.0, so dividing by it must raise
    with pytest.raises(ZeroDivisionError):
        rpn_eval([5.0, 2.0, 2.0, '-', '/'])


def test_zero_divided_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([0.0, 0.0, '/'])


def test_leftover_operands_do_not_raise_but_return_top():
    # Only the top of the stack is returned; extra operands are ignored.
    assert rpn_eval([1.0, 2.0, 3.0, '+']) == 5.0


def test_stack_not_fully_reduced_returns_last_pushed_value():
    assert rpn_eval([1.0, 2.0]) == 2.0
