import pytest
from rpn_eval import rpn_eval


def test_spec_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


def test_single_number():
    assert rpn_eval([7.5]) == 7.5


def test_add():
    assert rpn_eval([2.0, 3.0, '+']) == 5.0


@pytest.mark.parametrize("tokens,expected", [
    ([5.0, 3.0, '-'], 2.0),
    ([3.0, 5.0, '-'], -2.0),
    ([8.0, 2.0, '/'], 4.0),
    ([2.0, 8.0, '/'], 0.25),
    ([4.0, 3.0, '*'], 12.0),
    ([0.0, 5.0, '-'], -5.0),
    ([0.0, 5.0, '/'], 0.0),
    ([-2.0, 3.0, '*'], -6.0),
    ([1.5, 2.5, '+'], 4.0),
])
def test_binary_ops(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_nested_left():
    # (1+2)*(10-4) = 18
    assert rpn_eval([1.0, 2.0, '+', 10.0, 4.0, '-', '*']) == 18.0


def test_chain_operand_order():
    # 10 - (4 - 1) = 7
    assert rpn_eval([10.0, 4.0, 1.0, '-', '-']) == 7.0


def test_chain_division_order():
    # 100 / (10 / 5) = 50
    assert rpn_eval([100.0, 10.0, 5.0, '/', '/']) == 50.0


def test_left_assoc_sequence():
    # (10 - 4) - 1 = 5
    assert rpn_eval([10.0, 4.0, '-', 1.0, '-']) == 5.0


def test_multiple_ops_mixed():
    # 2 + 3*4 = 14
    assert rpn_eval([2.0, 3.0, 4.0, '*', '+']) == 14.0


def test_returns_float():
    assert isinstance(rpn_eval([6.0, 3.0, '/']), float)


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        rpn_eval([1.0, 0.0, '/'])


def test_empty_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


def test_operator_with_too_few_operands():
    with pytest.raises(IndexError):
        rpn_eval([1.0, '+'])


def test_operator_only():
    with pytest.raises(IndexError):
        rpn_eval(['+'])


def test_extra_operands_returns_top():
    assert rpn_eval([1.0, 2.0]) == 2.0


def test_extra_operands_with_op():
    assert rpn_eval([1.0, 2.0, 3.0, '+']) == 5.0


def test_does_not_mutate_input():
    tokens = [1.0, 2.0, '+']
    rpn_eval(tokens)
    assert tokens == [1.0, 2.0, '+']


def test_long_chain():
    tokens = [1.0] + [1.0, '+'] * 100
    assert rpn_eval(tokens) == 101.0
