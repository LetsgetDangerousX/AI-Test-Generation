import pytest

from possible_change import possible_change


def test_spec_example():
    assert possible_change([1, 5, 10, 25], 11) == 4


def test_us_coins_100():
    assert possible_change([1, 5, 10, 25], 100) == 242


def test_us_coins_with_fifty_100():
    assert possible_change([1, 5, 10, 25, 50], 100) == 292


@pytest.mark.parametrize(
    "coins,total,expected",
    [
        ([], 0, 1),
        ([1], 0, 1),
        ([1, 2, 3], 0, 1),
        ([5, 10], 0, 1),
    ],
)
def test_zero_total(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize("total", [1, 5, 100])
def test_empty_coins_positive_total(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize(
    "coins,total",
    [([1], -1), ([1, 2, 3], -5), ([], -1), ([5], -5)],
)
def test_negative_total(coins, total):
    assert possible_change(coins, total) == 0


@pytest.mark.parametrize(
    "coins,total,expected",
    [
        ([1], 5, 1),
        ([1], 100, 1),
        ([2], 3, 0),
        ([2], 4, 1),
        ([7], 49, 1),
        ([7], 50, 0),
        ([5, 10], 3, 0),
        ([5, 10], 10, 2),
        ([5, 10], 5, 1),
    ],
)
def test_small_cases(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize(
    "coins,total,expected",
    [
        ([1, 2], 5, 3),
        ([1, 2, 3], 4, 4),
        ([1, 2, 3], 5, 5),
        ([2, 5, 3, 6], 10, 5),
        ([1, 5, 10], 20, 9),
        ([1, 2, 5], 10, 10),
        ([3, 5], 8, 1),
        ([3, 5], 7, 0),
        ([3, 5], 9, 1),
        ([3, 5], 11, 1),
        ([3, 5], 15, 2),
    ],
)
def test_various(coins, total, expected):
    assert possible_change(coins, total) == expected


def test_order_independent():
    assert possible_change([25, 10, 5, 1], 11) == 4
    assert possible_change([10, 1, 25, 5], 11) == 4
    assert possible_change([6, 3, 2, 5], 10) == 5


def test_input_not_mutated():
    coins = [1, 5, 10, 25]
    possible_change(coins, 30)
    assert coins == [1, 5, 10, 25]


def test_unusable_coin_does_not_change_result():
    assert possible_change([1, 5, 10, 25, 1000], 11) == 4
