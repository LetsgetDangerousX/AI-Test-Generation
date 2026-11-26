import random

import pytest

from shunting_yard import shunting_yard


def eval_rpn(rpn):
    """Evaluate an RPN list containing ints and '+', '-', '*', '/' (integer ops)."""
    stack = []
    for tok in rpn:
        if isinstance(tok, int):
            stack.append(tok)
        else:
            b = stack.pop()
            a = stack.pop()
            if tok == '+':
                stack.append(a + b)
            elif tok == '-':
                stack.append(a - b)
            elif tok == '*':
                stack.append(a * b)
            elif tok == '/':
                stack.append(a / b)
            else:
                raise ValueError(tok)
    assert len(stack) == 1
    return stack[0]


# ---------- Spec examples ----------

def test_spec_example_left_assoc_minus():
    assert shunting_yard([10, '-', 5, '-', 2]) == [10, 5, '-', 2, '-']


def test_spec_example_minus_then_divide():
    assert shunting_yard([34, '-', 12, '/', 5]) == [34, 12, 5, '/', '-']


def test_spec_example_mixed_precedence_chain():
    assert shunting_yard([4, '+', 9, '*', 9, '-', 10, '+', 13]) == [
        4, 9, 9, '*', '+', 10, '-', 13, '+'
    ]


# ---------- Empty and single-token inputs ----------

def test_empty_input_returns_empty_list():
    assert shunting_yard([]) == []


def test_single_int_passthrough():
    assert shunting_yard([7]) == [7]


def test_single_zero():
    assert shunting_yard([0]) == [0]


def test_returns_list_type():
    assert isinstance(shunting_yard([1, '+', 2]), list)


# ---------- Single binary operator ----------

@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_single_operator_each_kind(op):
    assert shunting_yard([6, op, 3]) == [6, 3, op]


# ---------- Same-precedence left associativity ----------

@pytest.mark.parametrize("tokens, expected", [
    ([1, '-', 2, '-', 3], [1, 2, '-', 3, '-']),
    ([1, '+', 2, '+', 3], [1, 2, '+', 3, '+']),
    ([2, '*', 3, '*', 4], [2, 3, '*', 4, '*']),
    ([2, '/', 3, '/', 4], [2, 3, '/', 4, '/']),
    ([1, '+', 2, '-', 3], [1, 2, '+', 3, '-']),
    ([1, '-', 2, '+', 3], [1, 2, '-', 3, '+']),
    ([1, '*', 2, '/', 3], [1, 2, '*', 3, '/']),
    ([1, '/', 2, '*', 3], [1, 2, '/', 3, '*']),
])
def test_same_precedence_is_left_associative(tokens, expected):
    assert shunting_yard(tokens) == expected


# ---------- Different precedence levels ----------

@pytest.mark.parametrize("tokens, expected", [
    ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
    ([1, '*', 2, '+', 3], [1, 2, '*', 3, '+']),
    ([1, '-', 2, '*', 3], [1, 2, 3, '*', '-']),
    ([1, '*', 2, '-', 3], [1, 2, '*', 3, '-']),
    ([1, '/', 2, '+', 3], [1, 2, '/', 3, '+']),
    ([1, '+', 2, '/', 3], [1, 2, 3, '/', '+']),
])
def test_higher_precedence_binds_tighter(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_multiplication_chain_inside_addition():
    assert shunting_yard([1, '+', 2, '*', 3, '*', 4]) == [1, 2, 3, '*', 4, '*', '+']


def test_multiplication_then_addition_chain():
    assert shunting_yard([1, '*', 2, '+', 3, '*', 4]) == [1, 2, '*', 3, 4, '*', '+']


def test_mixed_five_operators():
    tokens = [1, '+', 2, '*', 3, '-', 4, '/', 5]
    assert shunting_yard(tokens) == [1, 2, 3, '*', '+', 4, 5, '/', '-']


def test_operator_stack_does_not_pop_lower_precedence_too_early():
    # '*' sits above '+'; the '+' must survive until the end.
    assert shunting_yard([1, '+', 2, '*', 3, '+', 4]) == [1, 2, 3, '*', '+', 4, '+']


def test_lower_precedence_after_higher_pops_both_correctly():
    # After '*' is on the stack, a '-' must flush '*' first, then stop at '+'.
    assert shunting_yard([1, '+', 2, '*', 3, '-', 4]) == [1, 2, 3, '*', '+', 4, '-']


# ---------- Negative, zero and boundary integers ----------

def test_negative_integers_are_operands():
    assert shunting_yard([-3, '+', -4]) == [-3, -4, '+']


def test_negative_with_multiplication():
    assert shunting_yard([-2, '*', 5, '-', -1]) == [-2, 5, '*', -1, '-']


def test_zeros_as_operands():
    assert shunting_yard([0, '*', 0, '+', 0]) == [0, 0, '*', 0, '+']


def test_large_integer_operand_preserved():
    big = 10 ** 18
    assert shunting_yard([big, '+', 1]) == [big, 1, '+']


def test_repeated_same_value_tokens():
    assert shunting_yard([5, '-', 5, '-', 5]) == [5, 5, '-', 5, '-']


# ---------- Long chains ----------

def test_long_left_associative_subtraction_chain():
    nums = list(range(1, 51))
    tokens = [nums[0]]
    for n in nums[1:]:
        tokens.extend(['-', n])
    expected = [nums[0]]
    for n in nums[1:]:
        expected.extend([n, '-'])
    assert shunting_yard(tokens) == expected


def test_long_addition_chain_matches_expected_shape():
    tokens = [1]
    for n in range(2, 21):
        tokens.extend(['+', n])
    expected = [1]
    for n in range(2, 21):
        expected.extend([n, '+'])
    assert shunting_yard(tokens) == expected


def test_long_multiplication_inside_addition_chain():
    # 1 + 2*3 + 4*5 + 6*7  ->  1 2 3 * + 4 5 * + 6 7 * +
    tokens = [1, '+', 2, '*', 3, '+', 4, '*', 5, '+', 6, '*', 7]
    expected = [1, 2, 3, '*', '+', 4, 5, '*', '+', 6, 7, '*', '+']
    assert shunting_yard(tokens) == expected


# ---------- Input handling ----------

def test_input_list_not_mutated():
    tokens = [1, '+', 2, '*', 3]
    snapshot = list(tokens)
    shunting_yard(tokens)
    assert tokens == snapshot


def test_returns_new_list_object():
    tokens = [1, '+', 2]
    result = shunting_yard(tokens)
    assert result is not tokens


def test_tuple_input_accepted():
    assert shunting_yard((1, '+', 2, '*', 3)) == [1, 2, 3, '*', '+']


def test_output_length_equals_input_length():
    tokens = [1, '+', 2, '*', 3, '-', 4, '/', 5]
    assert len(shunting_yard(tokens)) == len(tokens)


def test_output_contains_same_multiset_of_tokens():
    tokens = [9, '/', 3, '-', 2, '*', 7, '+', 1]
    result = shunting_yard(tokens)
    assert sorted(map(str, result)) == sorted(map(str, tokens))


# ---------- Output validity (RPN evaluation) ----------

@pytest.mark.parametrize("tokens, value", [
    ([10, '-', 5, '-', 2], 3),
    ([34, '-', 12, '/', 5], 34 - 12 / 5),
    ([4, '+', 9, '*', 9, '-', 10, '+', 13], 4 + 9 * 9 - 10 + 13),
    ([1, '+', 2, '*', 3, '-', 4, '/', 5], 1 + 2 * 3 - 4 / 5),
])
def test_rpn_evaluates_to_infix_value(tokens, value):
    assert eval_rpn(shunting_yard(tokens)) == pytest.approx(value)


def test_randomized_add_sub_mul_matches_python_precedence():
    rng = random.Random(20240601)
    for _ in range(200):
        count = rng.randint(1, 8)
        nums = [rng.randint(0, 9) for _ in range(count)]
        ops = [rng.choice('+-*') for _ in range(count - 1)]
        tokens = [nums[0]]
        infix = str(nums[0])
        for op, n in zip(ops, nums[1:]):
            tokens.extend([op, n])
            infix += f"{op}{n}"
        rpn = shunting_yard(tokens)
        assert eval_rpn(rpn) == eval(infix)
        assert len(rpn) == len(tokens)


# ---------- Error conditions ----------

def test_unknown_operator_with_pending_operator_raises_key_error():
    # With a non-empty operator stack, an unknown token is looked up in the
    # precedence table and fails.
    with pytest.raises(KeyError):
        shunting_yard([1, '+', '%'])


def test_string_number_treated_as_operator_raises_key_error():
    with pytest.raises(KeyError):
        shunting_yard([1, '+', '5'])
