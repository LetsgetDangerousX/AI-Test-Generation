import random
from collections import Counter
from fractions import Fraction

import pytest

from shunting_yard import shunting_yard

OPS = ['+', '-', '*', '/']


def eval_rpn(rpn):
    """Evaluate an RPN token list exactly using Fraction arithmetic."""
    apply = {
        '+': lambda a, b: a + b,
        '-': lambda a, b: a - b,
        '*': lambda a, b: a * b,
        '/': lambda a, b: a / b,
    }
    stack = []
    for tok in rpn:
        if isinstance(tok, int):
            stack.append(Fraction(tok))
        else:
            b = stack.pop()
            a = stack.pop()
            stack.append(apply[tok](a, b))
    assert len(stack) == 1
    return stack[0]


def random_infix(rng):
    """Build a random alternating int/operator token list with a fixed-seed RNG."""
    n_ops = rng.randint(0, 6)
    tokens = [rng.randint(-9, 9)]
    for _ in range(n_ops):
        tokens.append(rng.choice(OPS))
        tokens.append(rng.randint(-9, 9))
    return tokens


# ---------- Spec examples ----------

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


# ---------- Edge cases: empty and single values ----------

def test_empty_input_returns_empty_list():
    assert shunting_yard([]) == []


@pytest.mark.parametrize("value", [0, 1, -1, 7, 42, -999])
def test_single_integer_passes_through(value):
    assert shunting_yard([value]) == [value]


# ---------- Basic binary operations ----------

@pytest.mark.parametrize(
    "op",
    OPS,
)
def test_single_binary_operation(op):
    assert shunting_yard([6, op, 3]) == [6, 3, op]


# ---------- Precedence ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
        ([1, '*', 2, '+', 3], [1, 2, '*', 3, '+']),
        ([1, '-', 2, '*', 3], [1, 2, 3, '*', '-']),
        ([1, '*', 2, '-', 3], [1, 2, '*', 3, '-']),
        ([1, '/', 2, '+', 3], [1, 2, '/', 3, '+']),
        ([1, '+', 2, '/', 3], [1, 2, 3, '/', '+']),
        ([1, '-', 2, '/', 3], [1, 2, 3, '/', '-']),
        ([1, '/', 2, '-', 3], [1, 2, '/', 3, '-']),
    ],
)
def test_higher_precedence_binds_tighter(tokens, expected):
    assert shunting_yard(tokens) == expected


@pytest.mark.parametrize(
    "tokens, expected",
    [
        # '+' and '-' share precedence: left-to-right
        ([1, '+', 2, '-', 3], [1, 2, '+', 3, '-']),
        ([1, '-', 2, '+', 3], [1, 2, '-', 3, '+']),
        # '*' and '/' share precedence: left-to-right
        ([1, '*', 2, '/', 3], [1, 2, '*', 3, '/']),
        ([1, '/', 2, '*', 3], [1, 2, '/', 3, '*']),
    ],
)
def test_equal_precedence_is_left_associative(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- Associativity chains ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1, '+', 2, '+', 3], [1, 2, '+', 3, '+']),
        ([1, '-', 2, '-', 3, '-', 4], [1, 2, '-', 3, '-', 4, '-']),
        ([1, '/', 2, '/', 3], [1, 2, '/', 3, '/']),
        ([1, '*', 2, '*', 3, '*', 4], [1, 2, '*', 3, '*', 4, '*']),
        ([9, '-', 8, '-', 7, '-', 6, '-', 5],
         [9, 8, '-', 7, '-', 6, '-', 5, '-']),
    ],
)
def test_left_associative_chains(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- Longer mixed expressions ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([1, '+', 2, '*', 3, '-', 4], [1, 2, 3, '*', '+', 4, '-']),
        ([1, '+', 2, '*', 3, '+', 4, '*', 5],
         [1, 2, 3, '*', '+', 4, 5, '*', '+']),
        ([2, '*', 3, '+', 4, '*', 5, '-', 6],
         [2, 3, '*', 4, 5, '*', '+', 6, '-']),
        ([1, '+', 2, '*', 3, '*', 4, '+', 5],
         [1, 2, 3, '*', 4, '*', '+', 5, '+']),
        ([1, '*', 2, '-', 3, '/', 4],
         [1, 2, '*', 3, 4, '/', '-']),
    ],
)
def test_mixed_precedence_expressions(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- Integer value edge cases ----------

@pytest.mark.parametrize(
    "tokens, expected",
    [
        ([-3, '+', 2], [-3, 2, '+']),
        ([0, '*', 0], [0, 0, '*']),
        ([0, '-', 0], [0, 0, '-']),
        ([-5, '*', -4, '-', -3], [-5, -4, '*', -3, '-']),
        ([10 ** 12, '+', 10 ** 12 + 1], [10 ** 12, 10 ** 12 + 1, '+']),
        ([100, '/', 10, '/', 5], [100, 10, '/', 5, '/']),
    ],
)
def test_integer_boundary_values(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- Output invariants ----------

@pytest.mark.parametrize(
    "tokens",
    [
        [10, '-', 5, '-', 2],
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
        [1, '+', 2, '*', 3, '-', 4, '/', 5],
        [7],
        [],
    ],
)
def test_input_list_is_not_mutated(tokens):
    original = list(tokens)
    shunting_yard(tokens)
    assert tokens == original


def test_returns_new_list_object():
    tokens = [1, '+', 2]
    result = shunting_yard(tokens)
    assert result is not tokens


@pytest.mark.parametrize(
    "tokens",
    [
        [10, '-', 5, '-', 2],
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
        [3, '*', 4, '/', 2, '-', 1],
    ],
)
def test_output_is_permutation_of_input(tokens):
    result = shunting_yard(tokens)
    assert Counter(map(repr, result)) == Counter(map(repr, tokens))


@pytest.mark.parametrize(
    "tokens",
    [
        [1, '+', 2, '*', 3],
        [10, '-', 5, '-', 2],
        [4, '+', 9, '*', 9, '-', 10, '+', 13],
    ],
)
def test_integers_keep_their_relative_order(tokens):
    result = shunting_yard(tokens)
    ints_in = [t for t in tokens if isinstance(t, int)]
    ints_out = [t for t in result if isinstance(t, int)]
    assert ints_out == ints_in


@pytest.mark.parametrize("tokens", [[1, '+', 2], [3, '*', 4, '-', 5], [7]])
def test_output_length_matches_input_length(tokens):
    assert len(shunting_yard(tokens)) == len(tokens)


# ---------- Semantic check against Python evaluation ----------

def test_rpn_evaluation_matches_infix_evaluation():
    """Randomized (fixed-seed) check that RPN computes the same value as the infix expression."""
    rng = random.Random(20240601)
    checked = 0
    for _ in range(200):
        tokens = random_infix(rng)
        infix_src = " ".join(
            f"F({t})" if isinstance(t, int) else t for t in tokens
        )
        try:
            expected = eval(infix_src, {"F": Fraction})
        except ZeroDivisionError:
            continue
        rpn = shunting_yard(tokens)
        assert eval_rpn(rpn) == expected, (tokens, rpn)
        checked += 1
    assert checked > 100


def test_random_outputs_are_valid_rpn_shape():
    """Every prefix of a valid RPN output has at least as many operands as operators needed."""
    rng = random.Random(777)
    for _ in range(100):
        tokens = random_infix(rng)
        rpn = shunting_yard(tokens)
        depth = 0
        for tok in rpn:
            if isinstance(tok, int):
                depth += 1
            else:
                assert depth >= 2, (tokens, rpn)
                depth -= 1
        assert depth == 1, (tokens, rpn)
