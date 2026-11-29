import itertools
from fractions import Fraction

import pytest

from shunting_yard import shunting_yard


def test_empty_input():
    assert shunting_yard([]) == []


@pytest.mark.parametrize("number", [0, 1, 7, -3, 10**30])
def test_single_number(number):
    assert shunting_yard([number]) == [number]


@pytest.mark.parametrize("op", ["+", "-", "*", "/"])
def test_single_binary_operation(op):
    assert shunting_yard([6, op, 3]) == [6, 3, op]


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


@pytest.mark.parametrize(
    "first, second",
    [
        ("+", "+"),
        ("+", "-"),
        ("-", "+"),
        ("-", "-"),
        ("*", "*"),
        ("*", "/"),
        ("/", "*"),
        ("/", "/"),
        ("*", "+"),
        ("*", "-"),
        ("/", "+"),
        ("/", "-"),
    ],
)
def test_first_operator_applied_first(first, second):
    result = shunting_yard([1, first, 2, second, 3])
    assert result == [1, 2, first, 3, second]


@pytest.mark.parametrize(
    "first, second",
    [("+", "*"), ("+", "/"), ("-", "*"), ("-", "/")],
)
def test_higher_precedence_second_operator_applied_first(first, second):
    result = shunting_yard([1, first, 2, second, 3])
    assert result == [1, 2, 3, second, first]


@pytest.mark.parametrize(
    "tokens, expected",
    [
        (
            [1, "+", 2, "-", 3, "+", 4],
            [1, 2, "+", 3, "-", 4, "+"],
        ),
        (
            [8, "/", 4, "*", 2, "/", 1],
            [8, 4, "/", 2, "*", 1, "/"],
        ),
        (
            [1, "*", 2, "+", 3, "*", 4],
            [1, 2, "*", 3, 4, "*", "+"],
        ),
        (
            [1, "+", 2, "*", 3, "*", 4],
            [1, 2, 3, "*", 4, "*", "+"],
        ),
        (
            [1, "+", 2, "*", 3, "/", 4, "-", 5],
            [1, 2, 3, "*", 4, "/", "+", 5, "-"],
        ),
        (
            [1, "*", 2, "-", 3, "/", 4, "+", 5],
            [1, 2, "*", 3, 4, "/", "-", 5, "+"],
        ),
        (
            [1, "-", 2, "+", 3, "*", 4, "/", 5, "*", 6, "-", 7],
            [1, 2, "-", 3, 4, "*", 5, "/", 6, "*", "+", 7, "-"],
        ),
    ],
)
def test_longer_expressions(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_zero_and_negative_operands_are_preserved():
    tokens = [0, "-", -5, "*", 0]
    assert shunting_yard(tokens) == [0, -5, 0, "*", "-"]


def test_long_left_associative_chain():
    tokens = [0]
    expected = [0]
    for number in range(1, 200):
        tokens.extend(["-", number])
        expected.extend([number, "-"])
    assert shunting_yard(tokens) == expected


def test_input_is_not_mutated():
    tokens = [1, "+", 2, "*", 3]
    original = list(tokens)
    result = shunting_yard(tokens)
    assert tokens == original
    assert result is not tokens


def test_repeated_calls_do_not_share_state():
    first = shunting_yard([1, "+", 2])
    second = shunting_yard([3, "*", 4])
    assert first == [1, 2, "+"]
    assert second == [3, 4, "*"]


def test_accepts_one_shot_iterator():
    tokens = iter([2, "+", 3, "*", 4])
    assert shunting_yard(tokens) == [2, 3, 4, "*", "+"]


def _apply(op, left, right):
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    return left / right


def _evaluate_rpn(tokens):
    stack = []
    for token in tokens:
        if isinstance(token, int):
            stack.append(Fraction(token))
        else:
            right = stack.pop()
            left = stack.pop()
            stack.append(_apply(token, left, right))
    assert len(stack) == 1
    return stack[0]


@pytest.mark.parametrize("ops", list(itertools.product("+-*/", repeat=4)))
def test_rpn_value_matches_infix_value(ops):
    numbers = [101, 7, 13, 3, 17]
    tokens = [numbers[0]]
    source = f"Fraction({numbers[0]})"
    for op, number in zip(ops, numbers[1:]):
        tokens.extend([op, number])
        source += f" {op} Fraction({number})"

    result = shunting_yard(tokens)

    assert [t for t in result if isinstance(t, int)] == numbers
    assert sorted(t for t in result if isinstance(t, str)) == sorted(ops)
    assert _evaluate_rpn(result) == eval(source, {"Fraction": Fraction})


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        shunting_yard(bad_input)
