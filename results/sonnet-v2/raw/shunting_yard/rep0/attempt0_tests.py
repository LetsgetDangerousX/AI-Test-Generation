import itertools
import operator
from fractions import Fraction

import pytest

from shunting_yard import shunting_yard


OPS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


def evaluate_rpn(tokens):
    stack = []
    for token in tokens:
        if isinstance(token, int):
            stack.append(Fraction(token))
        else:
            right = stack.pop()
            left = stack.pop()
            stack.append(OPS[token](left, right))
    assert len(stack) == 1
    return stack[0]


def evaluate_infix(tokens):
    expression = " ".join(
        f"Fraction({t})" if isinstance(t, int) else t for t in tokens
    )
    return eval(expression, {"Fraction": Fraction})


@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([10, "-", 5, "-", 2], [10, 5, "-", 2, "-"]),
        ([34, "-", 12, "/", 5], [34, 12, 5, "/", "-"]),
        (
            [4, "+", 9, "*", 9, "-", 10, "+", 13],
            [4, 9, 9, "*", "+", 10, "-", 13, "+"],
        ),
    ],
)
def test_specification_examples(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_empty_input():
    assert shunting_yard([]) == []


@pytest.mark.parametrize("number", [0, 1, 7, -3, 10**30])
def test_single_operand(number):
    assert shunting_yard([number]) == [number]


@pytest.mark.parametrize("op", ["+", "-", "*", "/"])
def test_single_binary_operation(op):
    assert shunting_yard([8, op, 2]) == [8, 2, op]


@pytest.mark.parametrize(
    "first, second",
    list(itertools.product("+-", repeat=2))
    + list(itertools.product("*/", repeat=2)),
)
def test_equal_precedence_is_left_associative(first, second):
    tokens = [1, first, 2, second, 3]
    assert shunting_yard(tokens) == [1, 2, first, 3, second]


@pytest.mark.parametrize(
    "low, high", list(itertools.product("+-", "*/"))
)
def test_higher_precedence_second_binds_first(low, high):
    tokens = [1, low, 2, high, 3]
    assert shunting_yard(tokens) == [1, 2, 3, high, low]


@pytest.mark.parametrize(
    "high, low", list(itertools.product("*/", "+-"))
)
def test_higher_precedence_first_is_popped(high, low):
    tokens = [1, high, 2, low, 3]
    assert shunting_yard(tokens) == [1, 2, high, 3, low]


@pytest.mark.parametrize(
    "tokens, expected",
    [
        (
            [1, "+", 2, "*", 3, "/", 4],
            [1, 2, 3, "*", 4, "/", "+"],
        ),
        (
            [1, "*", 2, "+", 3, "*", 4],
            [1, 2, "*", 3, 4, "*", "+"],
        ),
        (
            [1, "-", 2, "*", 3, "-", 4],
            [1, 2, 3, "*", "-", 4, "-"],
        ),
        (
            [1, "+", 2, "-", 3, "+", 4],
            [1, 2, "+", 3, "-", 4, "+"],
        ),
        (
            [1, "/", 2, "*", 3, "/", 4],
            [1, 2, "/", 3, "*", 4, "/"],
        ),
        (
            [1, "+", 2, "*", 3, "*", 4, "-", 5],
            [1, 2, 3, "*", 4, "*", "+", 5, "-"],
        ),
        (
            [1, "*", 2, "-", 3, "/", 4, "+", 5, "*", 6],
            [1, 2, "*", 3, 4, "/", "-", 5, 6, "*", "+"],
        ),
    ],
)
def test_mixed_expressions(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_zero_and_negative_operands_are_kept_as_operands():
    tokens = [0, "+", -5, "*", 0]
    assert shunting_yard(tokens) == [0, -5, 0, "*", "+"]


def test_repeated_operands():
    assert shunting_yard([2, "*", 2, "+", 2]) == [2, 2, "*", 2, "+"]


def test_input_is_not_mutated():
    tokens = [1, "+", 2, "*", 3]
    original = list(tokens)
    shunting_yard(tokens)
    assert tokens == original


def test_returns_new_list():
    tokens = [1]
    result = shunting_yard(tokens)
    assert result is not tokens


def test_repeated_calls_do_not_share_state():
    assert shunting_yard([1, "+", 2]) == [1, 2, "+"]
    assert shunting_yard([3, "*", 4]) == [3, 4, "*"]
    assert shunting_yard([]) == []


def test_accepts_tuple_input():
    assert shunting_yard((1, "+", 2)) == [1, 2, "+"]


def test_long_left_associative_chain():
    tokens = [0]
    expected = [0]
    for number in range(1, 500):
        tokens += ["-", number]
        expected += [number, "-"]
    assert shunting_yard(tokens) == expected


@pytest.mark.parametrize("length", [1, 2, 3, 4])
def test_all_operator_combinations_preserve_value_and_order(length):
    numbers = [97, 3, 11, 5, 13]
    for operators in itertools.product("+-*/", repeat=length):
        tokens = [numbers[0]]
        for op, number in zip(operators, numbers[1:]):
            tokens += [op, number]
        result = shunting_yard(tokens)
        assert len(result) == len(tokens)
        assert [t for t in result if isinstance(t, int)] == numbers[: length + 1]
        assert evaluate_rpn(result) == evaluate_infix(tokens)


def test_non_iterable_input_raises_type_error():
    with pytest.raises(TypeError):
        shunting_yard(None)
