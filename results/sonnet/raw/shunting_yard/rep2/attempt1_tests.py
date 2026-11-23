import pytest
from shunting_yard import shunting_yard


def test_empty():
    assert shunting_yard([]) == []


def test_single_number():
    assert shunting_yard([5]) == [5]


def test_only_numbers_preserve_order():
    assert shunting_yard([1, 2, 3]) == [1, 2, 3]


@pytest.mark.parametrize("op", ['+', '-', '*', '/'])
def test_single_binary_op(op):
    assert shunting_yard([3, op, 4]) == [3, 4, op]


def test_left_assoc_minus():
    assert shunting_yard([10, '-', 5, '-', 2]) == [10, 5, '-', 2, '-']


def test_minus_div_precedence():
    assert shunting_yard([34, '-', 12, '/', 5]) == [34, 12, 5, '/', '-']


def test_mixed_example():
    assert shunting_yard([4, '+', 9, '*', 9, '-', 10, '+', 13]) == \
        [4, 9, 9, '*', '+', 10, '-', 13, '+']


def test_mul_then_add():
    assert shunting_yard([2, '*', 3, '+', 4]) == [2, 3, '*', 4, '+']


def test_add_then_mul():
    assert shunting_yard([2, '+', 3, '*', 4]) == [2, 3, 4, '*', '+']


def test_left_assoc_div():
    assert shunting_yard([8, '/', 4, '/', 2]) == [8, 4, '/', 2, '/']


def test_left_assoc_mul_div_equal_precedence():
    assert shunting_yard([8, '*', 4, '/', 2]) == [8, 4, '*', 2, '/']
    assert shunting_yard([8, '/', 4, '*', 2]) == [8, 4, '/', 2, '*']


def test_equal_precedence_add_sub():
    assert shunting_yard([1, '+', 2, '-', 3]) == [1, 2, '+', 3, '-']
    assert shunting_yard([1, '-', 2, '+', 3]) == [1, 2, '-', 3, '+']


def test_pop_multiple_ops_higher_than_incoming():
    assert shunting_yard([1, '+', 2, '*', 3, '-', 4]) == [1, 2, 3, '*', '+', 4, '-']


def test_increasing_then_flush():
    assert shunting_yard([1, '+', 2, '*', 3, '/', 4]) == [1, 2, 3, '*', 4, '/', '+']


def test_mul_chain_then_add_chain():
    assert shunting_yard([1, '*', 2, '*', 3, '+', 4, '+', 5]) == \
        [1, 2, '*', 3, '*', 4, '+', 5, '+']


def test_multi_digit_and_zero_and_negative_ints():
    assert shunting_yard([100, '+', 0, '*', 25]) == [100, 0, 25, '*', '+']
    assert shunting_yard([-3, '*', 7]) == [-3, 7, '*']


def test_low_op_does_not_pop_nothing_extra():
    # '*' then '+' then '*' : second '*' must not pop '+'
    assert shunting_yard([1, '*', 2, '+', 3, '*', 4]) == [1, 2, '*', 3, 4, '*', '+']


def test_sub_then_mul_then_sub():
    assert shunting_yard([1, '-', 2, '*', 3, '-', 4]) == [1, 2, 3, '*', '-', 4, '-']


def test_div_then_add_then_div():
    assert shunting_yard([9, '/', 3, '+', 8, '/', 2]) == [9, 3, '/', 8, 2, '/', '+']


def test_does_not_mutate_input():
    tokens = [1, '+', 2, '*', 3]
    shunting_yard(tokens)
    assert tokens == [1, '+', 2, '*', 3]


def test_returns_new_list():
    tokens = [1]
    assert shunting_yard(tokens) is not tokens


def test_invalid_operator_raises_when_compared_with_stack_op():
    with pytest.raises(KeyError):
        shunting_yard([1, '+', 2, '^', 3])
