import pytest
from rpn_eval import rpn_eval


def test_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_number():
    assert rpn_eval([7.5]) == 7.5


@pytest.mark.parametrize("tokens, expected", [
    ([1.0, 2.0, '+'], 3.0),
    ([5.0, 3.0, '-'], 2.0),
    ([3.0, 5.0, '-'], -2.0),
    ([4.0, 3.0, '*'], 12.0),
    ([6.0, 3.0, '/'], 2.0),
    ([3.0, 6.0, '/'], 0.5),
    ([1.0, 4.0, '/'], 0.25),
])
def test_basic_ops(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_operand_order_subtraction():
    assert rpn_eval([10.0, 2.0, '-']) == 8.0


def test_operand_order_division():
    assert rpn_eval([8.0, 2.0, '/']) == 4.0


def test_chain_left():
    assert rpn_eval([1.0, 2.0, '+', 3.0, '+', 4.0, '+']) == 10.0


def test_nested_right():
    # 2 * (3 + 4)
    assert rpn_eval([2.0, 3.0, 4.0, '+', '*']) == 14.0


def test_nested_sub_div():
    # (10 - 4) / (1 + 2)
    assert rpn_eval([10.0, 4.0, '-', 1.0, 2.0, '+', '/']) == 2.0


def test_deep_stack_subtraction():
    # 1 - (2 - (3 - 4)) = 1 - (2 - (-1)) = -2
    assert rpn_eval([1.0, 2.0, 3.0, 4.0, '-', '-', '-']) == -2.0


def test_deep_stack_division():
    # 100 / (20 / (10 / 5)) = 100 / 10 = 10
    assert rpn_eval([100.0, 20.0, 10.0, 5.0, '/', '/', '/']) == 10.0


def test_negative_numbers():
    assert rpn_eval([-3.0, -4.0, '*']) == 12.0
    assert rpn_eval([-3.0, 4.0, '+']) == 1.0


def test_zero_operations():
    assert rpn_eval([0.0, 5.0, '*']) == 0.0
    assert rpn_eval([0.0, 5.0, '/']) == 0.0
    assert rpn_eval([5.0, 0.0, '+']) == 5.0
    assert rpn_eval([5.0, 0.0, '-']) == 5.0


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, 0.0, '/'])


def test_result_is_float():
    assert isinstance(rpn_eval([1.0, 2.0, '+']), float)


def test_float_precision():
    assert rpn_eval([0.5, 0.25, '+']) == 0.75
    assert rpn_eval([1.5, 2.0, '*']) == 3.0


def test_empty_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


def test_operator_with_too_few_operands():
    with pytest.raises(IndexError):
        rpn_eval(['+'])
    with pytest.raises(IndexError):
        rpn_eval([1.0, '+'])


def test_extra_operands_returns_top():
    assert rpn_eval([1.0, 2.0, 3.0]) == 3.0
    assert rpn_eval([1.0, 2.0, 3.0, '+']) == 5.0


def test_input_not_mutated():
    tokens = [1.0, 2.0, '+']
    rpn_eval(tokens)
    assert tokens == [1.0, 2.0, '+']
