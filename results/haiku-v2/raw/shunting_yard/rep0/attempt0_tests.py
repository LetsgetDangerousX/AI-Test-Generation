import collections
import operator
import random

import pytest

from shunting_yard import shunting_yard


OPS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
}


def evaluate_rpn(rpn):
    """Evaluate an RPN token list containing ints and the operators + - * /."""
    stack = []
    for token in rpn:
        if isinstance(token, int):
            stack.append(token)
        else:
            b = stack.pop()
            a = stack.pop()
            stack.append(OPS[token](a, b))
    assert len(stack) == 1, f"malformed RPN: {rpn!r}"
    return stack[0]


# ---------------------------------------------------------------------------
# Spec examples
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([10, '-', 5, '-', 2], [10, 5, '-', 2, '-']),
        ([34, '-', 12, '/', 5], [34, 12, 5, '/', '-']),
        ([4, '+', 9, '*', 9, '-', 10, '+', 13],
         [4, 9, 9, '*', '+', 10, '-', 13, '+']),
    ],
)
def test_spec_examples(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------------------------------------------------------------------------
# Empty and single-operand inputs (boundary values)
# ---------------------------------------------------------------------------

def test_empty_input_returns_empty_list():
    assert shunting_yard([]) == []


@pytest.mark.parametrize("value", [0, 1, 7, -3, 10**18, -10**18])
def test_single_number_is_returned_unchanged(value):
    assert shunting_yard([value]) == [value]


def test_zero_as_operand_is_a_number_not_an_operator():
    assert shunting_yard([0, '+', 0]) == [0, 0, '+']


# ---------------------------------------------------------------------------
# Single binary operator, each operator in isolation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1, '+', 2], [1, 2, '+']),
        ([1, '-', 2], [1, 2, '-']),
        ([1, '*', 2], [1, 2, '*']),
        ([1, '/', 2], [1, 2, '/']),
        ([12, '+', 345], [12, 345, '+']),
        ([-4, '*', -3], [-4, -3, '*']),
        ([5, '-', -5], [5, -5, '-']),
    ],
)
def test_single_binary_operator(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------------------------------------------------------------------------
# Precedence: higher-precedence operators bind tighter
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        # * binds tighter than + on the right
        ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
        # * binds tighter than + on the left
        ([1, '*', 2, '+', 3], [1, 2, '*', 3, '+']),
        # * binds tighter than - on the right
        ([1, '-', 2, '*', 3], [1, 2, 3, '*', '-']),
        # / binds tighter than - on the right
        ([1, '-', 2, '/', 3], [1, 2, 3, '/', '-']),
        # * binds tighter than - on the left
        ([1, '*', 2, '-', 3], [1, 2, '*', 3, '-']),
        # / binds tighter than + on the left
        ([8, '/', 4, '+', 2], [8, 4, '/', 2, '+']),
        # + pops before a following * is pushed
        ([1, '+', 2, '*', 3, '-', 4], [1, 2, 3, '*', '+', 4, '-']),
        # Multiplication chain mixed with addition on both sides
        ([1, '+', 2, '+', 3, '*', 4, '*', 5],
         [1, 2, '+', 3, 4, '*', 5, '*', '+']),
        ([1, '-', 2, '*', 3, '/', 4], [1, 2, 3, '*', 4, '/', '-']),
        ([7, '-', 3, '*', 2, '+', 8, '/', 4],
         [7, 3, 2, '*', '-', 8, 4, '/', '+']),
        # Equal-precedence operators at different levels
        ([0, '*', 0, '+', 0], [0, 0, '*', 0, '+']),
    ],
)
def test_precedence_ordering(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------------------------------------------------------------------------
# Associativity: equal-precedence operators are left-associative
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([10, '-', 5, '-', 2], [10, 5, '-', 2, '-']),
        ([8, '/', 4, '/', 2], [8, 4, '/', 2, '/']),
        ([1, '+', 2, '-', 3], [1, 2, '+', 3, '-']),
        ([1, '-', 2, '+', 3], [1, 2, '-', 3, '+']),
        ([2, '*', 3, '/', 4], [2, 3, '*', 4, '/']),
        ([2, '/', 3, '*', 4], [2, 3, '/', 4, '*']),
        ([8, '-', 4, '-', 2, '-', 1], [8, 4, '-', 2, '-', 1, '-']),
        ([1, '+', 2, '-', 3, '+', 4, '-', 5],
         [1, 2, '+', 3, '-', 4, '+', 5, '-']),
    ],
)
def test_left_associativity(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_long_left_associative_addition_chain():
    n = 500
    tokens = [0]
    for k in range(1, n + 1):
        tokens += ['+', k]

    expected = [0, 1, '+']
    for k in range(2, n + 1):
        expected += [k, '+']

    result = shunting_yard(tokens)
    assert result == expected
    assert evaluate_rpn(result) == sum(range(n + 1))


# ---------------------------------------------------------------------------
# Output structure invariants
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens",
    [
        [1, '+', 2],
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
        [7, '-', 3, '*', 2, '+', 8, '/', 4],
        [1, '+', 2, '+', 3, '*', 4, '*', 5],
    ],
)
def test_output_has_same_length_as_input(tokens):
    assert len(shunting_yard(tokens)) == len(tokens)


@pytest.mark.parametrize(
    "tokens",
    [
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
        [7, '-', 3, '*', 2, '+', 8, '/', 4],
        [1, '*', 2, '+', 3, '-', 4, '/', 5],
    ],
)
def test_output_preserves_multiset_of_tokens(tokens):
    result = shunting_yard(tokens)
    assert collections.Counter(map(repr, result)) == collections.Counter(
        map(repr, tokens)
    )


@pytest.mark.parametrize(
    "tokens",
    [
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
        [34, '-', 12, '/', 5],
        [1, '+', 2, '*', 3, '-', 4],
    ],
)
def test_numbers_appear_in_original_order(tokens):
    numbers_in = [t for t in tokens if isinstance(t, int)]
    numbers_out = [t for t in shunting_yard(tokens) if isinstance(t, int)]
    assert numbers_out == numbers_in


def test_result_is_a_list():
    assert isinstance(shunting_yard([1, '+', 2]), list)


def test_result_is_a_new_object():
    tokens = [1, '+', 2]
    result = shunting_yard(tokens)
    assert result is not tokens


def test_input_list_is_not_mutated():
    tokens = [4, '+', 9, '*', 9, '-', 10, '+', 13]
    snapshot = list(tokens)
    shunting_yard(tokens)
    assert tokens == snapshot


def test_tuple_input_is_accepted():
    assert shunting_yard((1, '+', 2, '*', 3)) == [1, 2, 3, '*', '+']


def test_repeated_calls_are_deterministic():
    tokens = [7, '-', 3, '*', 2, '+', 8, '/', 4]
    assert shunting_yard(tokens) == shunting_yard(tokens)


def test_operators_only_appear_after_their_operands():
    # With the precondition satisfied, a valid RPN never has an operator
    # with fewer than two items on the stack; evaluate_rpn would raise
    # IndexError otherwise.
    tokens = [4, '+', 9, '*', 9, '-', 10, '+', 13]
    assert evaluate_rpn(shunting_yard(tokens)) == 4 + 9 * 9 - 10 + 13


# ---------------------------------------------------------------------------
# Semantic correctness via independent evaluation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tokens, expected_value",
    [
        ([10, '-', 5, '-', 2], 3),
        ([34, '-', 12, '/', 5], 34 - 12 / 5),
        ([4, '+', 9, '*', 9, '-', 10, '+', 13], 4 + 9 * 9 - 10 + 13),
        ([1, '+', 2, '*', 3, '-', 4], 3),
        ([7, '-', 3, '*', 2, '+', 8, '/', 4], 3.0),
    ],
)
def test_rpn_evaluates_to_expected_value(tokens, expected_value):
    assert evaluate_rpn(shunting_yard(tokens)) == expected_value


def test_random_expressions_match_python_evaluation():
    # Fixed seed keeps this deterministic.
    rng = random.Random(20240601)
    for _ in range(300):
        n_ops = rng.randint(0, 8)
        tokens = [rng.randint(-9, 9)]
        for _ in range(n_ops):
            tokens.append(rng.choice(['+', '-', '*']))
            tokens.append(rng.randint(-9, 9))

        infix = " ".join(str(t) for t in tokens)
        expected = eval(infix)  # Python applies the same precedence rules
        result = shunting_yard(tokens)

        assert len(result) == len(tokens), infix
        assert evaluate_rpn(result) == expected, infix
</br>
