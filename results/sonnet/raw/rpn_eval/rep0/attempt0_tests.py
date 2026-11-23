import pytest
from rpn_eval import rpn_eval


def test_spec_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_number():
    assert rpn_eval([7.0]) == 7.0


def test_negative_number_single():
    assert rpn_eval([-2.5]) == -2.5


@pytest.mark.parametrize("tokens,expected", [
    ([1.0, 2.0, '+'], 3.0),
    ([5.0, 3.0, '-'], 2.0),
    ([3.0, 5.0, '-'], -2.0),
    ([4.0, 3.0, '*'], 12.0),
    ([8.0, 2.0, '/'], 4.0),
    ([2.0, 8.0, '/'], 0.25),
    ([1.0, 4.0, '/'], 0.25),
])
def test_basic_ops(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_subtraction_order_nested():
    # 10 - (2 - 3) = 11
    assert rpn_eval([10.0, 2.0, 3.0, '-', '-']) == 11.0


def test_division_order_nested():
    # 8 / (4 / 2) = 4
    assert rpn_eval([8.0, 4.0, 2.0, '/', '/']) == 4.0


def test_left_nested_subtraction():
    # (10 - 2) - 3 = 5
    assert rpn_eval([10.0, 2.0, '-', 3.0, '-']) == 5.0


def test_left_nested_division():
    # (8 / 4) / 2 = 1
    assert rpn_eval([8.0, 4.0, '/', 2.0, '/']) == 1.0


def test_multiple_ops_mixed():
    # (2 + 3) * (4 - 1) = 15
    assert rpn_eval([2.0, 3.0, '+', 4.0, 1.0, '-', '*']) == 15.0


def test_chain_of_additions():
    assert rpn_eval([1.0, 2.0, 3.0, 4.0, '+', '+', '+']) == 10.0


def test_deep_stack_then_ops():
    # 1 - (2 - (3 - 4)) = 1 - (2 - -1) = -2
    assert rpn_eval([1.0, 2.0, 3.0, 4.0, '-', '-', '-']) == -2.0


def test_multiply_by_zero():
    assert rpn_eval([0.0, 5.0, '*']) == 0.0


def test_negative_operands():
    assert rpn_eval([-3.0, 2.0, '*']) == -6.0
    assert rpn_eval([-3.0, -2.0, '-']) == -1.0


def test_float_fraction():
    assert rpn_eval([1.5, 2.5, '+']) == 4.0
    assert rpn_eval([0.5, 0.5, '*']) == 0.25


def test_result_is_float():
    assert isinstance(rpn_eval([6.0, 3.0, '/']), float)


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, 0.0, '/'])


def test_zero_divided():
    assert rpn_eval([0.0, 5.0, '/']) == 0.0


def test_empty_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


def test_operator_without_operands():
    with pytest.raises(IndexError):
        rpn_eval(['+'])


def test_operator_with_one_operand():
    with pytest.raises(IndexError):
        rpn_eval([1.0, '+'])


def test_extra_operands_returns_top():
    assert rpn_eval([1.0, 2.0]) == 2.0
    assert rpn_eval([1.0, 2.0, 3.0, '+']) == 5.0
