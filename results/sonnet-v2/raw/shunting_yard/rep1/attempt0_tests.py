import itertools

import pytest

from shunting_yard import shunting_yard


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
def test_single_number(number):
    assert shunting_yard([number]) == [number]


@pytest.mark.parametrize("op", ["+", "-", "*", "/"])
def test_single_operator(op):
    assert shunting_yard([8, op, 2]) == [8, 2, op]


@pytest.mark.parametrize(
    "first, second, expected",
    [
        ("+", "+", [1, 2, "+", 3, "+"]),
        ("+", "-", [1, 2, "+", 3, "-"]),
        ("+", "*", [1, 2, 3, "*", "+"]),
        ("+", "/", [1, 2, 3, "/", "+"]),
        ("-", "+", [1, 2, "-", 3, "+"]),
        ("-", "-", [1, 2, "-", 3, "-"]),
        ("-", "*", [1, 2, 3, "*", "-"]),
        ("-", "/", [1, 2, 3, "/", "-"]),
        ("*", "+", [1, 2, "*", 3, "+"]),
        ("*", "-", [1, 2, "*", 3, "-"]),
        ("*", "*", [1, 2, "*", 3, "*"]),
        ("*", "/", [1, 2, "*", 3, "/"]),
        ("/", "+", [1, 2, "/", 3, "+"]),
        ("/", "-", [1, 2, "/", 3, "-"]),
        ("/", "*", [1, 2, "/", 3, "*"]),
        ("/", "/", [1, 2, "/", 3, "/"]),
    ],
)
def test_every_operator_pair(first, second, expected):
    assert shunting_yard([1, first, 2, second, 3]) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        # A low-precedence operator must pop several stacked operators.
        (
            [1, "+", 2, "*", 3, "-", 4],
            [1, 2, 3, "*", "+", 4, "-"],
        ),
        (
            [1, "-", 2, "/", 3, "+", 4],
            [1, 2, 3, "/", "-", 4, "+"],
        ),
        # A high-precedence operator must not pop a low-precedence one.
        (
            [1, "+", 2, "*", 3, "/", 4],
            [1, 2, 3, "*", 4, "/", "+"],
        ),
        (
            [1, "*", 2, "+", 3, "*", 4],
            [1, 2, "*", 3, 4, "*", "+"],
        ),
        (
            [1, "+", 2, "*", 3, "+", 4, "*", 5],
            [1, 2, 3, "*", "+", 4, 5, "*", "+"],
        ),
        (
            [1, "/", 2, "-", 3, "/", 4, "-", 5],
            [1, 2, "/", 3, 4, "/", "-", 5, "-"],
        ),
    ],
)
def test_mixed_precedence_chains(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_zero_operands_are_kept():
    assert shunting_yard([0, "+", 0, "*", 0]) == [0, 0, 0, "*", "+"]


def test_negative_and_multi_digit_operands():
    tokens = [-5, "*", 1000, "-", -42]
    assert shunting_yard(tokens) == [-5, 1000, "*", -42, "-"]


def test_long_left_associative_chain():
    tokens = [0]
    expected = [0]
    for number in range(1, 200):
        tokens += ["-", number]
        expected += [number, "-"]
    assert shunting_yard(tokens) == expected


def test_input_is_not_mutated():
    tokens = [1, "+", 2, "*", 3]
    shunting_yard(tokens)
    assert tokens == [1, "+", 2, "*", 3]


def test_returns_new_list():
    tokens = [1]
    result = shunting_yard(tokens)
    assert result == [1]
    assert result is not tokens


def test_repeated_calls_do_not_share_state():
    assert shunting_yard([1, "+", 2]) == [1, 2, "+"]
    assert shunting_yard([3, "*", 4]) == [3, 4, "*"]
    assert shunting_yard([]) == []


def _reference_rpn(tokens):
    """Split at the rightmost lowest-precedence operator."""
    if len(tokens) == 1:
        return [tokens[0]]
    for group in (("+", "-"), ("*", "/")):
        for index in range(len(tokens) - 2, 0, -2):
            if tokens[index] in group:
                return (
                    _reference_rpn(tokens[:index])
                    + _reference_rpn(tokens[index + 1:])
                    + [tokens[index]]
                )
    raise AssertionError("no operator found")


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5])
def test_all_operator_sequences(length):
    for operators in itertools.product("+-*/", repeat=length):
        tokens = [1]
        for number, op in enumerate(operators, start=2):
            tokens += [op, number]
        assert shunting_yard(tokens) == _reference_rpn(tokens), tokens


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        shunting_yard(bad_input)
