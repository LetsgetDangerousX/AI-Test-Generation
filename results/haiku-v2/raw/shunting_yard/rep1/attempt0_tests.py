import operator
import random

import pytest

from shunting_yard import shunting_yard


OPS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.floordiv,
}


def evaluate_rpn(rpn):
    """Evaluate an RPN token list containing ints and the operators + - * /."""
    stack = []
    for tok in rpn:
        if isinstance(tok, int):
            stack.append(tok)
        else:
            b = stack.pop()
            a = stack.pop()
            stack.append(OPS[tok](a, b))
    assert len(stack) == 1
    return stack[0]


# ---------------------------------------------------------------------------
# Examples from the specification
# ---------------------------------------------------------------------------

def test_spec_example_left_associative_subtraction():
    assert shunting_yard([10, '-', 5, '-', 2]) == [10, 5, '-', 2, '-']


def test_spec_example_division_binds_tighter_than_subtraction():
    assert shunting_yard([34, '-', 12, '/', 5]) == [34, 12, 5, '/', '-']


def test_spec_example_mixed_precedence_chain():
    assert shunting_yard([4, '+', 9, '*', 9, '-', 10, '+', 13]) == [
        4, 9, 9, '*', '+', 10, '-', 13, '+'
    ]


# ---------------------------------------------------------------------------
# Edge cases: empty and single-token inputs
# ---------------------------------------------------------------------------

def test_empty_input_returns_empty_list():
    assert shunting_yard([]) == []


def test_single_integer_is_passed_through():
    assert shunting_yard([7]) == [7]


def test_single_zero_is_passed_through():
    assert shunting_yard([0]) == [0]


def test_only_integers_are_output_in_order():
    assert shunting_yard([1, 2, 3, 4]) == [1, 2, 3, 4]


def test_return_type_is_list():
    assert isinstance(shunting_yard([1, '+', 2]), list)


# ---------------------------------------------------------------------------
# Single operator cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_single_binary_operator(op):
    assert shunting_yard([6, op, 3]) == [6, 3, op]


# ---------------------------------------------------------------------------
# Precedence: higher-precedence operators bind first
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
        ([1, '*', 2, '+', 3], [1, 2, '*', 3, '+']),
        ([1, '-', 2, '/', 3], [1, 2, 3, '/', '-']),
        ([1, '/', 2, '-', 3], [1, 2, '/', 3, '-']),
        ([1, '+', 2, '/', 3], [1, 2, 3, '/', '+']),
        ([1, '*', 2, '-', 3], [1, 2, '*', 3, '-']),
    ],
)
def test_higher_precedence_operator_binds_first(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_multiplication_then_addition_then_multiplication():
    assert shunting_yard([2, '*', 3, '+', 4, '*', 5]) == [2, 3, '*', 4, 5, '*', '+']


def test_addition_before_multiplication_left_operand():
    # '+' pushed, then '*' must not pop '+'
    assert shunting_yard([1, '+', 2, '*', 3, '*', 4]) == [1, 2, 3, '*', 4, '*', '+']


def test_mixed_precedence_full_expression():
    # 1+2*3-4/5 -> 1 2 3 * + 4 5 / -
    assert shunting_yard([1, '+', 2, '*', 3, '-', 4, '/', 5]) == [
        1, 2, 3, '*', '+', 4, 5, '/', '-'
    ]


def test_lower_precedence_after_higher_pops_higher_first():
    # 1-2/3*4 -> ((1-(2/3))*4) ... postfix: 1 2 3 / 4 * -
    assert shunting_yard([1, '-', 2, '/', 3, '*', 4]) == [
        1, 2, 3, '/', 4, '*', '-'
    ]


# ---------------------------------------------------------------------------
# Associativity: all binary operators are left-associative
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_same_operator_chain_is_left_associative(op):
    assert shunting_yard([8, op, 4, op, 2]) == [8, 4, op, 2, op]


def test_long_subtraction_chain_is_left_associative():
    assert shunting_yard([1, '-', 2, '-', 3, '-', 4, '-', 5]) == [
        1, 2, '-', 3, '-', 4, '-', 5, '-'
    ]


def test_long_division_chain_is_left_associative():
    assert shunting_yard([64, '/', 4, '/', 2, '/', 2]) == [
        64, 4, '/', 2, '/', 2, '/'
    ]


def test_mixed_plus_minus_same_precedence_is_left_associative():
    assert shunting_yard([1, '+', 2, '-', 3]) == [1, 2, '+', 3, '-']
    assert shunting_yard([1, '-', 2, '+', 3]) == [1, 2, '-', 3, '+']


def test_mixed_times_divide_same_precedence_is_left_associative():
    assert shunting_yard([12, '/', 3, '*', 2]) == [12, 3, '/', 2, '*']
    assert shunting_yard([12, '*', 3, '/', 2]) == [12, 3, '*', 2, '/']


def test_right_hand_side_subtraction_not_reordered():
    # a - b - c must not become a - (b - c)
    assert shunting_yard([9, '-', 4, '-', 1]) == [9, 4, '-', 1, '-']


# ---------------------------------------------------------------------------
# Integer values and boundary values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value", [-1, -100, 0, 1, 42, 10**18, -(10**18)])
def test_integer_values_preserved(value):
    assert shunting_yard([value]) == [value]


def test_negative_integers_as_operands():
    assert shunting_yard([-3, '+', -4]) == [-3, -4, '+']


def test_zero_operands_are_not_evaluated():
    assert shunting_yard([0, '/', 0]) == [0, 0, '/']


def test_large_integer_operands():
    big = 10**18
    assert shunting_yard([big, '*', big]) == [big, big, '*']


def test_multi_digit_integers_are_single_tokens():
    assert shunting_yard([100, '+', 200, '*', 300]) == [100, 200, 300, '*', '+']


# ---------------------------------------------------------------------------
# Input handling
# ---------------------------------------------------------------------------

def test_input_list_is_not_mutated():
    tokens = [4, '+', 9, '*', 9, '-', 10, '+', 13]
    snapshot = list(tokens)
    shunting_yard(tokens)
    assert tokens == snapshot


def test_returns_new_list_object():
    tokens = [1, '+', 2]
    result = shunting_yard(tokens)
    assert result is not tokens


def test_repeated_calls_are_independent():
    first = shunting_yard([1, '+', 2, '*', 3])
    second = shunting_yard([1, '+', 2, '*', 3])
    assert first == second == [1, 2, 3, '*', '+']


def test_calls_with_different_inputs_do_not_share_state():
    shunting_yard([1, '*', 2, '*', 3])
    assert shunting_yard([5, '+', 6]) == [5, 6, '+']


def test_output_length_matches_input_length():
    tokens = [1, '+', 2, '*', 3, '-', 4, '/', 5]
    assert len(shunting_yard(tokens)) == len(tokens)


def test_output_contains_same_tokens_as_input():
    tokens = [1, '+', 2, '*', 3, '-', 4, '/', 5]
    result = shunting_yard(tokens)
    assert sorted(map(str, result)) == sorted(map(str, tokens))


def test_output_operators_are_postfix_not_prefix():
    # Operators must come after their operands in the output.
    result = shunting_yard([2, '*', 3])
    assert result == [2, 3, '*']
    assert result != ['*', 2, 3]


# ---------------------------------------------------------------------------
# Property-based checks with a fixed seed
# ---------------------------------------------------------------------------

def _random_expression(rng, max_operands):
    count = rng.randint(1, max_operands)
    tokens = []
    ops = []
    for i in range(count):
        if i > 0:
            ops.append(rng.choice(['+', '-', '*', '/']))
        tokens.append(rng.randint(1, 9))
    # Interleave operands and operators.
    interleaved = []
    for i, operand in enumerate(tokens):
        if i > 0:
            interleaved.append(ops[i - 1])
        interleaved.append(operand)
    return interleaved


def _infix_string(tokens):
    parts = []
    for tok in tokens:
        parts.append(str(tok))
    text = ''.join(parts)
    # Python's // has the same precedence and associativity as our '/'.
    return text.replace('/', '//')


def test_rpn_evaluation_matches_python_infix_evaluation():
    rng = random.Random(20240601)
    for _ in range(300):
        tokens = _random_expression(rng, 10)
        expected = eval(_infix_string(tokens))
        actual = evaluate_rpn(shunting_yard(tokens))
        assert actual == expected, tokens


def test_random_expressions_output_length_and_operand_order():
    rng = random.Random(777)
    for _ in range(200):
        tokens = _random_expression(rng, 12)
        result = shunting_yard(tokens)
        assert len(result) == len(tokens)
        operands_in = [t for t in tokens if isinstance(t, int)]
        operands_out = [t for t in result if isinstance(t, int)]
        assert operands_in == operands_out
