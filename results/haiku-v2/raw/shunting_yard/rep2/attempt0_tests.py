import operator
import random

import pytest

from shunting_yard import shunting_yard


def _eval_rpn(rpn):
    """Evaluate an RPN token list containing ints and '+', '-', '*'."""
    ops = {'+': operator.add, '-': operator.sub, '*': operator.mul}
    stack = []
    for tok in rpn:
        if isinstance(tok, int):
            stack.append(tok)
        else:
            assert len(stack) >= 2, "operator applied with fewer than two operands"
            b = stack.pop()
            a = stack.pop()
            stack.append(ops[tok](a, b))
    assert len(stack) == 1, "RPN did not reduce to a single value"
    return stack[0]


def _random_expr(rng, n_ops):
    """Build an alternating int/operator token list using + - * only."""
    tokens = []
    for i in range(n_ops + 1):
        if i:
            tokens.append(rng.choice(['+', '-', '*']))
        tokens.append(rng.randint(-9, 9))
    return tokens


def _to_python_src(tokens):
    """Render tokens as Python source; Python's precedence matches the algorithm."""
    parts = []
    for t in tokens:
        parts.append(f"({t})" if isinstance(t, int) else t)
    return " ".join(parts)


# ---------- spec examples ----------

def test_spec_example_subtraction_chain():
    assert shunting_yard([10, '-', 5, '-', 2]) == [10, 5, '-', 2, '-']


def test_spec_example_subtraction_then_division():
    assert shunting_yard([34, '-', 12, '/', 5]) == [34, 12, 5, '/', '-']


def test_spec_example_mixed_precedence_chain():
    assert shunting_yard([4, '+', 9, '*', 9, '-', 10, '+', 13]) == [
        4, 9, 9, '*', '+', 10, '-', 13, '+'
    ]


# ---------- basic and boundary inputs ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([], []),
        ([0], [0]),
        ([7], [7]),
        ([-3], [-3]),
        ([10**18], [10**18]),
        ([1, '+', 2], [1, 2, '+']),
        ([1, '-', 2], [1, 2, '-']),
        ([1, '*', 2], [1, 2, '*']),
        ([1, '/', 2], [1, 2, '/']),
        ([0, '/', 0], [0, 0, '/']),
        ([-3, '+', -4], [-3, -4, '+']),
    ],
    ids=[
        "empty", "single_zero", "single_positive", "single_negative",
        "large_int", "add", "sub", "mul", "div", "zero_operands", "negative_operands",
    ],
)
def test_basic_and_boundary_inputs(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- precedence ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
        ([1, '*', 2, '+', 3], [1, 2, '*', 3, '+']),
        ([1, '-', 2, '/', 3], [1, 2, 3, '/', '-']),
        ([1, '/', 2, '-', 3], [1, 2, '/', 3, '-']),
        ([1, '+', 2, '*', 3, '-', 4], [1, 2, 3, '*', '+', 4, '-']),
        ([1, '+', 2, '*', 3, '+', 4, '*', 5], [1, 2, 3, '*', '+', 4, 5, '*', '+']),
        ([1, '+', 2, '-', 3, '*', 4, '/', 5], [1, 2, '+', 3, 4, '*', 5, '/', '-']),
    ],
    ids=[
        "mul_before_add", "mul_first_then_add", "div_before_sub", "sub_after_div",
        "mul_between_adds", "two_mul_blocks", "all_four_operators",
    ],
)
def test_precedence_is_respected(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- left associativity and equal precedence ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([8, '/', 4, '/', 2], [8, 4, '/', 2, '/']),
        ([1, '+', 2, '+', 3, '+', 4], [1, 2, '+', 3, '+', 4, '+']),
        ([1, '-', 2, '+', 3], [1, 2, '-', 3, '+']),
        ([1, '+', 2, '-', 3], [1, 2, '+', 3, '-']),
        ([1, '*', 2, '*', 3], [1, 2, '*', 3, '*']),
        ([1, '/', 2, '*', 3], [1, 2, '/', 3, '*']),
        ([1, '*', 2, '/', 3], [1, 2, '*', 3, '/']),
        ([10, '-', 5, '-', 2, '-', 1], [10, 5, '-', 2, '-', 1, '-']),
    ],
    ids=[
        "div_chain", "add_chain", "sub_then_add", "add_then_sub",
        "mul_chain", "div_then_mul", "mul_then_div", "sub_chain_four",
    ],
)
def test_equal_precedence_is_left_associative(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_long_addition_chain_structure():
    tokens = []
    for i in range(1000):
        if i:
            tokens.append('+')
        tokens.append(i)
    expected = [0]
    for i in range(1, 1000):
        expected += [i, '+']
    assert shunting_yard(tokens) == expected


# ---------- input handling ----------

def test_input_list_is_not_mutated():
    tokens = [4, '+', 9, '*', 9, '-', 10, '+', 13]
    snapshot = list(tokens)
    shunting_yard(tokens)
    assert tokens == snapshot


def test_returns_new_list_object():
    tokens = [1, '+', 2]
    result = shunting_yard(tokens)
    assert result is not tokens
    assert isinstance(result, list)


def test_repeated_calls_are_independent():
    tokens = [1, '+', 2, '*', 3]
    first = shunting_yard(tokens)
    second = shunting_yard(tokens)
    assert first == second == [1, 2, 3, '*', '+']


def test_tuple_input_is_accepted():
    assert shunting_yard((1, '+', 2, '*', 3)) == [1, 2, 3, '*', '+']


def test_generator_input_is_accepted():
    assert shunting_yard(iter([1, '+', 2])) == [1, 2, '+']


def test_output_preserves_operand_order():
    operands = [5, 3, 8, 1]
    tokens = [operands[0], '-', operands[1], '*', operands[2], '+', operands[3]]
    result = shunting_yard(tokens)
    ints_in_output = [t for t in result if isinstance(t, int)]
    assert ints_in_output == operands


# ---------- semantic correctness (property-style, fixed seed) ----------

def test_rpn_evaluates_to_same_value_as_python_infix():
    rng = random.Random(20240601)
    for _ in range(300):
        tokens = _random_expr(rng, rng.randint(0, 8))
        rpn = shunting_yard(tokens)
        assert len(rpn) == len(tokens)
        assert _eval_rpn(rpn) == eval(_to_python_src(tokens))
