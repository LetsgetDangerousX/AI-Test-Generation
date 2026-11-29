import pytest

from rpn_eval import rpn_eval


def test_docstring_example():
    assert rpn_eval([3.0, 5.0, '+', 2.0, '/']) == 4.0


@pytest.mark.parametrize("value", [0.0, 1.0, -7.5, 1e300, float("inf")])
def test_single_value(value):
    assert rpn_eval([value]) == value


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([8.0, 2.0, '+'], 10.0),
        ([8.0, 2.0, '-'], 6.0),
        ([8.0, 2.0, '*'], 16.0),
        ([8.0, 2.0, '/'], 4.0),
        ([2.0, 8.0, '-'], -6.0),
        ([2.0, 8.0, '/'], 0.25),
        ([-3.0, -4.0, '+'], -7.0),
        ([-3.0, -4.0, '-'], 1.0),
        ([-3.0, -4.0, '*'], 12.0),
        ([-9.0, 3.0, '/'], -3.0),
        ([7.0, 2.0, '/'], 3.5),
        ([0.5, 0.25, '+'], 0.75),
        ([0.0, 5.0, '/'], 0.0),
        ([5.0, 0.0, '*'], 0.0),
        ([5.0, 0.0, '+'], 5.0),
        ([5.0, 0.0, '-'], 5.0),
    ],
)
def test_binary_operations(tokens, expected):
    assert rpn_eval(tokens) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([10.0, 3.0, '-', 2.0, '-'], 5.0),
        ([10.0, 3.0, 2.0, '-', '-'], 9.0),
        ([100.0, 5.0, '/', 2.0, '/'], 10.0),
        ([100.0, 10.0, 2.0, '/', '/'], 20.0),
        ([2.0, 3.0, 4.0, '*', '+'], 14.0),
        ([2.0, 3.0, '+', 4.0, '*'], 20.0),
        ([5.0, 1.0, 2.0, '+', 4.0, '*', '+', 3.0, '-'], 14.0),
        ([20.0, 4.0, '-', 6.0, 2.0, '-', '/'], 4.0),
        ([1.0, 2.0, 3.0, 4.0, '+', '+', '+'], 10.0),
        ([2.0, 3.0, '*', 4.0, 5.0, '*', '-'], -14.0),
    ],
)
def test_compound_expressions(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_result_is_float():
    result = rpn_eval([6.0, 3.0, '/'])
    assert isinstance(result, float)
    assert result == 2.0


def test_float_arithmetic_is_not_rounded():
    assert rpn_eval([0.1, 0.2, '+']) == 0.1 + 0.2


def test_true_division_not_floor_division():
    assert rpn_eval([-7.0, 2.0, '/']) == -3.5


def test_long_expression():
    tokens = [0.0] + [1.0, '+'] * 1000
    assert rpn_eval(tokens) == 1000.0


def test_deep_stack():
    tokens = [1.0] * 500 + ['+'] * 499
    assert rpn_eval(tokens) == 500.0


def test_leftover_values_returns_top_of_stack():
    assert rpn_eval([1.0, 2.0, 3.0]) == 3.0


def test_leftover_value_below_result():
    assert rpn_eval([9.0, 2.0, 3.0, '+']) == 5.0


def test_input_not_mutated():
    tokens = [3.0, 5.0, '+', 2.0, '/']
    rpn_eval(tokens)
    assert tokens == [3.0, 5.0, '+', 2.0, '/']


def test_repeated_calls_do_not_share_state():
    assert rpn_eval([1.0, 2.0]) == 2.0
    with pytest.raises(IndexError):
        rpn_eval(['+'])


def test_accepts_iterator():
    assert rpn_eval(iter([4.0, 5.0, '*'])) == 20.0


def test_empty_input_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


@pytest.mark.parametrize("operator", ['+', '-', '*', '/'])
def test_operator_without_operands_raises(operator):
    with pytest.raises(IndexError):
        rpn_eval([operator])


@pytest.mark.parametrize("operator", ['+', '-', '*', '/'])
def test_operator_with_one_operand_raises(operator):
    with pytest.raises(IndexError):
        rpn_eval([1.0, operator])


def test_underflow_after_valid_operation_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, 2.0, '+', '*'])


@pytest.mark.parametrize(
    "tokens",
    [
        [1.0, 0.0, '/'],
        [0.0, 0.0, '/'],
        [1.0, 2.0, 2.0, '-', '/'],
    ],
)
def test_division_by_zero_raises(tokens):
    with pytest.raises(ZeroDivisionError):
        rpn_eval(tokens)
