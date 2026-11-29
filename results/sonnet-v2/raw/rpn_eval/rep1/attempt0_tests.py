import math

import pytest

from rpn_eval import rpn_eval


def test_docstring_example():
    assert rpn_eval([3.0, 5.0, "+", 2.0, "/"]) == 4.0


@pytest.mark.parametrize("value", [0.0, 1.0, -7.5, 1e308, 5e-324])
def test_single_value_is_returned(value):
    assert rpn_eval([value]) == value


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([6.0, 3.0, "+"], 9.0),
        ([6.0, 3.0, "-"], 3.0),
        ([6.0, 3.0, "*"], 18.0),
        ([6.0, 3.0, "/"], 2.0),
        ([3.0, 6.0, "-"], -3.0),
        ([3.0, 6.0, "/"], 0.5),
        ([7.0, 2.0, "/"], 3.5),
        ([-7.0, 2.0, "/"], -3.5),
        ([-6.0, -3.0, "+"], -9.0),
        ([-6.0, -3.0, "-"], -3.0),
        ([-6.0, -3.0, "*"], 18.0),
        ([-6.0, -3.0, "/"], 2.0),
        ([2.5, 0.25, "+"], 2.75),
        ([2.5, 0.25, "-"], 2.25),
        ([2.5, 0.5, "*"], 1.25),
        ([2.5, 0.5, "/"], 5.0),
        ([0.0, 5.0, "/"], 0.0),
        ([5.0, 0.0, "*"], 0.0),
        ([5.0, 0.0, "+"], 5.0),
        ([0.0, 5.0, "-"], -5.0),
    ],
)
def test_binary_operations(tokens, expected):
    assert rpn_eval(tokens) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        # (10 - 4) - 3
        ([10.0, 4.0, "-", 3.0, "-"], 3.0),
        # 10 - (4 - 3)
        ([10.0, 4.0, 3.0, "-", "-"], 9.0),
        # (100 / 5) / 2
        ([100.0, 5.0, "/", 2.0, "/"], 10.0),
        # 100 / (10 / 2)
        ([100.0, 10.0, 2.0, "/", "/"], 20.0),
        # (2 + 3) * 4
        ([2.0, 3.0, "+", 4.0, "*"], 20.0),
        # 2 + (3 * 4)
        ([2.0, 3.0, 4.0, "*", "+"], 14.0),
        # (8 - 2) / (1 + 2)
        ([8.0, 2.0, "-", 1.0, 2.0, "+", "/"], 2.0),
        # 5 + ((1 + 2) * 4) - 3
        ([5.0, 1.0, 2.0, "+", 4.0, "*", "+", 3.0, "-"], 14.0),
        # 20 - (2 * 3) - (8 / 4)
        ([20.0, 2.0, 3.0, "*", "-", 8.0, 4.0, "/", "-"], 12.0),
    ],
)
def test_compound_expressions(tokens, expected):
    assert rpn_eval(tokens) == expected


def test_result_is_float():
    result = rpn_eval([2.0, 3.0, "*"])
    assert isinstance(result, float)
    assert result == 6.0


def test_floating_point_is_not_rounded():
    assert rpn_eval([0.1, 0.2, "+"]) == 0.1 + 0.2


def test_non_terminating_division():
    assert rpn_eval([1.0, 3.0, "/"]) == 1.0 / 3.0


def test_infinity_operand():
    assert rpn_eval([float("inf"), 1.0, "-"]) == float("inf")


def test_nan_operand_propagates():
    assert math.isnan(rpn_eval([float("nan"), 1.0, "+"]))


def test_leftover_values_returns_top_of_stack():
    assert rpn_eval([1.0, 2.0, 3.0]) == 3.0


def test_leftover_values_after_operation_returns_top():
    assert rpn_eval([9.0, 2.0, 3.0, "+"]) == 5.0


def test_long_chain():
    tokens = [0.0] + [1.0, "+"] * 5000
    assert rpn_eval(tokens) == 5000.0


def test_deep_stack():
    tokens = [1.0] * 5000 + ["+"] * 4999
    assert rpn_eval(tokens) == 5000.0


def test_input_list_is_not_mutated():
    tokens = [3.0, 5.0, "+", 2.0, "/"]
    original = list(tokens)
    rpn_eval(tokens)
    assert tokens == original


def test_repeated_calls_do_not_share_state():
    assert rpn_eval([1.0, 2.0]) == 2.0
    with pytest.raises(IndexError):
        rpn_eval(["+"])


def test_accepts_any_iterable():
    assert rpn_eval(iter([8.0, 2.0, "/"])) == 4.0


@pytest.mark.parametrize(
    "tokens",
    [
        [1.0, 0.0, "/"],
        [0.0, 0.0, "/"],
        [-1.0, 0.0, "/"],
        [1.0, 2.0, 2.0, "-", "/"],
    ],
)
def test_division_by_zero_raises(tokens):
    with pytest.raises(ZeroDivisionError):
        rpn_eval(tokens)


def test_empty_input_raises():
    with pytest.raises(IndexError):
        rpn_eval([])


@pytest.mark.parametrize("symbol", ["+", "-", "*", "/"])
def test_operator_without_operands_raises(symbol):
    with pytest.raises(IndexError):
        rpn_eval([symbol])


@pytest.mark.parametrize("symbol", ["+", "-", "*", "/"])
def test_operator_with_one_operand_raises(symbol):
    with pytest.raises(IndexError):
        rpn_eval([1.0, symbol])


def test_too_many_operators_raises():
    with pytest.raises(IndexError):
        rpn_eval([1.0, 2.0, "+", "*"])
