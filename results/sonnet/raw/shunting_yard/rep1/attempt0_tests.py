import pytest
from shunting_yard import shunting_yard


@pytest.mark.parametrize("tokens, expected", [
    ([], []),
    ([5], [5]),
    ([0], [0]),
    ([10, '-', 5, '-', 2], [10, 5, '-', 2, '-']),
    ([34, '-', 12, '/', 5], [34, 12, 5, '/', '-']),
    ([4, '+', 9, '*', 9, '-', 10, '+', 13],
     [4, 9, 9, '*', '+', 10, '-', 13, '+']),
    ([1, '+', 2], [1, 2, '+']),
    ([1, '-', 2], [1, 2, '-']),
    ([1, '*', 2], [1, 2, '*']),
    ([1, '/', 2], [1, 2, '/']),
])
def test_basic(tokens, expected):
    assert shunting_yard(tokens) == expected


@pytest.mark.parametrize("tokens, expected", [
    # left associativity for equal precedence
    ([1, '+', 2, '+', 3], [1, 2, '+', 3, '+']),
    ([1, '-', 2, '+', 3], [1, 2, '-', 3, '+']),
    ([1, '+', 2, '-', 3], [1, 2, '+', 3, '-']),
    ([8, '/', 4, '*', 2], [8, 4, '/', 2, '*']),
    ([8, '*', 4, '/', 2], [8, 4, '*', 2, '/']),
    ([8, '/', 4, '/', 2], [8, 4, '/', 2, '/']),
    ([2, '*', 3, '*', 4], [2, 3, '*', 4, '*']),
])
def test_left_associativity(tokens, expected):
    assert shunting_yard(tokens) == expected


@pytest.mark.parametrize("tokens, expected", [
    ([1, '+', 2, '*', 3], [1, 2, 3, '*', '+']),
    ([1, '*', 2, '+', 3], [1, 2, '*', 3, '+']),
    ([1, '-', 2, '/', 3], [1, 2, 3, '/', '-']),
    ([1, '/', 2, '-', 3], [1, 2, '/', 3, '-']),
    ([1, '+', 2, '*', 3, '+', 4], [1, 2, 3, '*', '+', 4, '+']),
    ([1, '*', 2, '+', 3, '*', 4], [1, 2, '*', 3, 4, '*', '+']),
    ([1, '+', 2, '*', 3, '*', 4], [1, 2, 3, '*', 4, '*', '+']),
    ([1, '+', 2, '+', 3, '*', 4], [1, 2, '+', 3, 4, '*', '+']),
    ([1, '-', 2, '-', 3, '*', 4, '/', 5],
     [1, 2, '-', 3, 4, '*', 5, '/', '-']),
    ([1, '*', 2, '-', 3, '+', 4, '/', 5],
     [1, 2, '*', 3, '-', 4, 5, '/', '+']),
])
def test_precedence(tokens, expected):
    assert shunting_yard(tokens) == expected


def test_large_numbers_and_negative_ints():
    assert shunting_yard([100, '+', 2000, '*', -3]) == [100, 2000, -3, '*', '+']


def test_does_not_mutate_input():
    tokens = [1, '+', 2, '*', 3]
    copy = list(tokens)
    shunting_yard(tokens)
    assert tokens == copy


def test_returns_list():
    assert isinstance(shunting_yard([1, '+', 2]), list)


def test_long_chain():
    tokens = [1]
    for i in range(2, 51):
        tokens += ['+', i]
    expected = [1]
    for i in range(2, 51):
        expected += [i, '+']
    assert shunting_yard(tokens) == expected


def test_invalid_operator_raises():
    with pytest.raises(KeyError):
        shunting_yard([1, '^', 2, '+', 3])
