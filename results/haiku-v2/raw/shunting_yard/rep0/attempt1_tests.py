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


def test_bool_is_treated_as_int_operand():
    # bool is a subclass of int, so isinstance() routes it to the output.
    assert shunting_yard([True, '+', False]) == [True, False, '+']


def test_generator_input_is_accepted():
    assert shunting_yard(iter([1, '+', 2, '*', 3])) == [1, 2, 3, '*', '+']


def test_very_long_run_of_numbers_is_passed_through_in_order():
    tokens = list(range(1000))
    assert shunting_yard(tokens) == tokens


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
        # + arriving with * on the stack pops only the *
        ([2, '*', 3, '+', 4, '*', 5], [2, 3, '*', 4, 5, '*', '+']),
        # - pops * and then - (multi-pop), then * is pushed for the next term
        ([1, '-', 2, '*', 3, '-', 4, '/', 5],
         [1, 2, 3, '*', '-', 4, 5, '/', '-']),
    ],
)
def test_precedence_ordering(tokens, expected):
    assert shunting_yard(tokens) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        # Strictly higher on stack top: no pop when * arrives after +
        ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
        # Strictly higher on stack top: no pop when / arrives after -
        ([1, '-', 2, '/', 3], [1, 2, 3, '/', '-']),
        # Equal precedence pops: + arriving after - pops the -
        ([1, '-', 2, '+', 3], [1, 2, '-', 3, '+']),
        # Equal precedence pops: * arriving after / pops the /
        ([1, '/', 2, '*', 3], [1, 2, '/', 3, '*']),
    ],
)
def test_pop_decision_depends_on_strict_vs_equal_precedence(tokens, expected):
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
        ([1, '*', 2, '*', 3, '*', 4], [1, 2, '*', 3, '*', 4, '*']),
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


@pytest.mark.parametrize(
    "tokens",
    [
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
        [7, '-', 3, '*', 2, '+', 8, '/', 4],
        [1, '*', 2, '+', 3, '-', 4, '/', 5],
    ],
)
def test_operators_appear_in_output_in_a_valid_rpn_shape(tokens):
    # Every prefix of a valid RPN with n operands has at least one more
    # operand than operators (stack depth never drops below 1 once started).
    result = shunting_yard(tokens)
    depth = 0
    for token in result:
        if isinstance(token, int):
            depth += 1
        else:
            assert depth >= 2, f"operator {token!r} lacks two operands in {result!r}"
            depth -= 1
    assert depth == 1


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


def test_repeated_calls_do_not_share_state():
    first = shunting_yard([1, '+', 2, '*', 3])
    shunting_yard([9, '-', 8, '/', 7])
    second = shunting_yard([1, '+', 2, '*', 3])
    assert first == second == [1, 2, 3, '*', '+']


# ---------------------------------------------------------------------------
# Operator-only and operator-heavy inputs (precondition-compatible)
# ---------------------------------------------------------------------------

def test_single_operator_token_is_emitted():
    assert shunting_yard(['+']) == ['+']


def test_two_equal_precedence_operators_only_are_reversed_by_flush():
    # '-' pops the '+' (equal precedence), then the flush emits '-'.
    assert shunting_yard(['+', '-']) == ['+', '-']


def test_flush_emits_stack_in_lifo_order():
    # Stack after the numbers is [+, *]; flush must pop * first, then +.
    assert shunting_yard([1, '+', 2, '*', 3]) == [1, 2, 3, '*', '+']


# ---------------------------------------------------------------------------
# Precondition violations: unsupported tokens
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", ['%', '**', '(', ')', '^', '10', '+-'])
def test_unsupported_operator_raises_key_error_when_operator_stack_nonempty(bad):
    # The unsupported token is only looked up in the precedence table when
    # an operator is already on the stack.
    with pytest.raises(KeyError):
        shunting_yard([1, '+', 2, bad, 3])


@pytest.mark.parametrize("bad", [2.0, 1.5])
def test_float_operand_raises_key_error_when_operator_stack_nonempty(bad):
    with pytest.raises(KeyError):
        shunting_yard([1, '+', bad])


def test_list_token_raises_type_error_when_operator_stack_nonempty():
    # Lists are unhashable, so the precedence lookup fails.
    with pytest.raises(TypeError):
        shunting_yard([1, '+', [2]])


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
        ([2, '*', 3, '+', 4, '*', 5], 2 * 3 + 4 * 5),
        ([1, '-', 2, '*', 3, '-', 4, '/', 5], 1 - 2 * 3 - 4 / 5),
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
        expected = eval(infix, {"__builtins__": {}}, {})
        result = shunting_yard(tokens)

        assert len(result) == len(tokens), infix
        assert evaluate_rpn(result) == expected, infix
