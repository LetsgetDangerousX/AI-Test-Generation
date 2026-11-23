import pytest

from possible_change import possible_change


def test_spec_example():
    assert possible_change([1, 5, 10, 25], 11) == 4


@pytest.mark.parametrize(
    "coins,total,expected",
    [
        ([1, 2, 3], 4, 4),
        ([2, 5, 3, 6], 10, 5),
        ([1, 2, 5], 5, 4),
        ([1, 2], 3, 2),
        ([1, 2, 3], 10, 14),
        ([1, 2, 5, 10], 10, 11),
        ([1, 5, 10, 25], 100, 242),
        ([1, 5, 10, 25, 50], 100, 292),
    ],
)
def test_various(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize(
    "coins,total,expected",
    [
        ([1], 5, 1),
        ([5], 5, 1),
        ([2], 4, 1),
        ([2], 3, 0),
        ([3, 5], 8, 1),
        ([3, 5], 7, 0),
        ([5, 10], 3, 0),
        ([7], 7, 1),
        ([7], 14, 1),
        ([7], 15, 0),
    ],
)
def test_single_and_sparse_coins(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize("coins", [[], [1], [1, 2, 3], [5, 10]])
def test_zero_total_is_one_way(coins):
    assert possible_change(coins, 0) == 1


@pytest.mark.parametrize("total", [1, 5, 100])
def test_empty_coins_positive_total(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize("coins,total", [([1], -5), ([1, 2], -1), ([], -1)])
def test_negative_total(coins, total):
    assert possible_change(coins, total) == 0


def test_order_independent():
    assert possible_change([25, 10, 5, 1], 11) == 4
    assert possible_change([10, 1, 25, 5], 11) == 4
    assert possible_change([3, 2, 1], 10) == 14


def test_coin_larger_than_total_ignored():
    assert possible_change([1, 100], 5) == 1
    assert possible_change([100, 1, 2], 4) == 3


def test_input_not_mutated():
    coins = [1, 5, 10]
    possible_change(coins, 20)
    assert coins == [1, 5, 10]


def test_duplicate_coins_counted_separately():
    assert possible_change([1, 1], 2) == 3
