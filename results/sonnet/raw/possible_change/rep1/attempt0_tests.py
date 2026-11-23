import pytest
from possible_change import possible_change


def test_spec_example():
    assert possible_change([1, 5, 10, 25], 11) == 4


def test_total_zero():
    assert possible_change([1, 2, 3], 0) == 1


def test_total_zero_empty_coins():
    assert possible_change([], 0) == 1


def test_empty_coins_positive_total():
    assert possible_change([], 5) == 0


def test_negative_total():
    assert possible_change([1, 2], -1) == 0


def test_negative_total_empty():
    assert possible_change([], -3) == 0


def test_single_coin_divisible():
    assert possible_change([5], 10) == 1


def test_single_coin_not_divisible():
    assert possible_change([5], 11) == 0


def test_single_coin_one():
    assert possible_change([1], 7) == 1


def test_coin_equals_total():
    assert possible_change([7], 7) == 1


def test_coin_larger_than_total():
    assert possible_change([10], 5) == 0


def test_two_coins():
    assert possible_change([1, 2], 4) == 3


def test_classic_123_4():
    assert possible_change([1, 2, 3], 4) == 4


def test_classic_2_5_3_6_10():
    assert possible_change([2, 5, 3, 6], 10) == 5


def test_order_independent():
    assert possible_change([25, 10, 5, 1], 11) == 4
    assert possible_change([5, 1, 25, 10], 11) == 4


def test_us_coins_100():
    assert possible_change([1, 5, 10, 25], 100) == 242


def test_us_coins_5():
    assert possible_change([1, 5, 10, 25], 5) == 2


def test_us_coins_10():
    assert possible_change([1, 5, 10, 25], 10) == 4


def test_us_coins_25():
    assert possible_change([1, 5, 10, 25], 25) == 13


def test_no_one_coin_unreachable():
    assert possible_change([2, 4], 7) == 0


def test_coins_2_4_8():
    assert possible_change([2, 4], 8) == 3


def test_input_not_mutated():
    coins = [1, 5, 10]
    possible_change(coins, 20)
    assert coins == [1, 5, 10]


def test_combinations_not_permutations():
    assert possible_change([1, 2], 3) == 2


def test_tuple_coins():
    assert possible_change((1, 2, 3), 4) == 4


@pytest.mark.parametrize("coins,total,expected", [
    ([1], 0, 1),
    ([2], 1, 0),
    ([1, 2], 1, 1),
    ([1, 2], 2, 2),
    ([1, 2, 5], 5, 4),
    ([3, 5], 8, 1),
    ([3, 5], 7, 0),
    ([1, 2, 3], 10, 14),
])
def test_parametrized(coins, total, expected):
    assert possible_change(coins, total) == expected
