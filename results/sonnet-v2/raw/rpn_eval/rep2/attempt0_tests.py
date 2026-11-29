import math

import pytest

from rpn_eval import rpn_eval


def test_docstring_example():
    assert rpn_eval([3.0, 5.0, "+", 2.0, "/"]) == 4.0


@pytest.mark.parametrize("value", [0.0, 1.0, -1.0, 3.5, 1e300, -1e-300])
def test_single_value(value):
    assert rpn_eval([value]) == value


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([7.0, 2.0, "+"], 9.0),
        ([7.0, 2.0, "-"], 5.0),
        ([7.0, 2.0, "*"], 14.0),
        ([7.0, 2.0, "/"], 3.5),
        ([2.0, 7.0, "-"], -5.0),
        ([2.0, 8.0, "/"], 0.25),
        ([-6.0, 3.0, "+"], -3.0),
        ([-6.0, -3.0, "-"], -3.0),
        ([-6.0, -3.0, "*"], 18.0),
        ([-6.0, 3.0, "/"], -2.0),
        ([0.0, 5.0, "/"], 0.0),
        ([5.0, 0.0, "*"], 0.0),
        ([5.0, 0.0, "+"], 5.0),
        ([5.0, 0.0, "-"], 5.0),
    ],
)
def test_binary_operations(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_true_division_not_floor_division():
    assert rpn_eval([-7.0, 2.0, "/"]) == -3.5


def test_float_addition_uses_float_arithmetic():
    assert rpn_eval([0.1, 0.2, "+"]) == 0.1 + 0.2


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1.0, 2.0, "+", 3.0, "*"], 9.0),
        ([1.0, 2.0, 3.0, "*", "+"], 7.0),
        ([10.0, 4.0, 3.0, "-", "-"], 9.0),
        ([10.0, 4.0, "-", 3.0, "-"], 3.0),
        ([100.0, 10.0, 5.0, "/", "/"], 50.0),
        ([100.0, 10.0, "/", 5.0, "/"], 2.0),
        ([5.0, 1.0, 2.0, "+", 4.0, "*", "+", 3.0, "-"], 14.0),
        ([8.0, 2.0, "-", 9.0, 6.0, "-", "/"], 2.0),
        ([2.0, 3.0, "*", 4.0, 5.0, "*", "-"], -14.0),
        ([1.0, 2.0, 3.0, 4.0, 5.0, "+", "+", "+", "+"], 15.0),
    ],
)
def test_compound_expressions(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_result_is_float():
    result = rpn_eval([2.0, 3.0, "+"])
    assert isinstance(result, float)
    assert result == 5.0


def test_long_expression():
    tokens = [0.0] + [1.0, "+"] * 5000
    assert rpn_eval(tokens) == 5000.0


def test_deep_stack():
    tokens = [1.0] * 5000 + ["+"] * 4999
    assert rpn_eval(tokens) == 5000.0


def test_leftover_values_returns_top_of_stack():
    assert rpn_eval([1.0, 2.0, 3.0]) == 3.0


def test_leftover_after_operation_returns_latest_result():
    assert rpn_eval([10.0, 2.0, 3.0, "+"]) == 5.0


def test_input_list_not_mutated():
    tokens = [3.0, 5.0, "+", 2.0, "/"]
    rpn_eval(tokens)
    assert tokens == [3.0, 5.0, "+", 2.0, "/"]


def test_repeated_calls_are_independent():
    assert rpn_eval([1.0, 2.0]) == 2.0
    with pytest.raises(IndexError):
        rpn_eval(["+"])


def test_accepts_tuple():
    assert rpn_eval((6.0, 3.0, "-")) == 3.0


def test_accepts_iterator():
    assert rpn_eval(iter([6.0, 3.0, "*"])) == 18.0


def test_infinity_operand():
    assert rpn_eval([float("inf"), 1.0, "+"]) == float("inf")


def test_nan_operand_propagates():
    assert math.isnan(rpn_eval([float("nan"), 1.0, "+"]))


@pytest.mark.parametrize(
    "tokens",
    [
        [1.0, 0.0, "/"],
        [0.0, 0.0, "/"],
        [1.0, 2.0, 2.0, "-", "/"],
    ],
)
def test_division_by_zero(tokens):
    with pytest.raises(ZeroDivisionError):
        rpn_eval(tokens)


@pytest.mark.parametrize(
    "tokens",
    [
        [],
        ["+"],
        ["-"],
        ["*"],
        ["/"],
        [1.0, "+"],
        [1.0, "-"],
        [1.0, "*"],
        [1.0, "/"],
        [1.0, 2.0, "+", "*"],
        ["+", 1.0, 2.0],
    ],
)
def test_insufficient_operands(tokens):
    with pytest.raises(IndexError):
        rpn_eval(tokens)
