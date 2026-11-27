import itertools

import pytest

from possible_change import possible_change


def brute_force_count(coins, total):
    ranges = [range(total // coin + 1) for coin in coins]
    return sum(
        1
        for counts in itertools.product(*ranges)
        if sum(c * n for c, n in zip(coins, counts)) == total
    )


def test_spec_example():
    assert possible_change([1, 5, 10, 25], 11) == 4


@pytest.mark.parametrize(
    "coins",
    [[], [1], [5], [1, 5, 10, 25]],
)
def test_zero_total_has_exactly_one_way(coins):
    assert possible_change(coins, 0) == 1


@pytest.mark.parametrize("total", [1, 2, 11, 100])
def test_no_coins_positive_total_has_no_way(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize(
    "coins, total",
    [
        ([1], -1),
        ([1, 5, 10], -5),
        ([5], -100),
        ([], -1),
    ],
)
def test_negative_total_has_no_way(coins, total):
    assert possible_change(coins, total) == 0


@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1], 1, 1),
        ([1], 100, 1),
        ([2], 1, 0),
        ([2], 2, 1),
        ([2], 3, 0),
        ([2], 4, 1),
        ([7], 49, 1),
        ([7], 50, 0),
    ],
)
def test_single_coin(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1, 2], 1, 1),
        ([1, 2], 2, 2),
        ([1, 2], 3, 2),
        ([1, 2], 10, 6),
        ([1, 2, 3], 4, 4),
        ([1, 2, 3], 10, 14),
        ([1, 2, 5], 5, 4),
        ([2, 5, 3, 6], 10, 5),
        ([3, 5, 7], 8, 1),
        ([3, 5, 7], 15, 3),
        ([1, 5, 10, 25], 1, 1),
        ([1, 5, 10, 25], 4, 1),
        ([1, 5, 10, 25], 5, 2),
        ([1, 5, 10, 25], 6, 2),
        ([1, 5, 10, 25], 10, 4),
        ([1, 5, 10, 25], 25, 13),
        ([1, 5, 10, 25], 100, 242),
        ([1, 5, 10, 25, 50], 100, 292),
    ],
)
def test_multiple_coins(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize(
    "coins, total",
    [
        ([5, 10], 3),
        ([5, 10], 12),
        ([2, 4, 6], 7),
        ([100], 99),
    ],
)
def test_unreachable_total(coins, total):
    assert possible_change(coins, total) == 0


def test_coin_larger_than_total_is_ignored():
    assert possible_change([1, 50], 10) == 1


def test_coin_equal_to_total_counts_once():
    assert possible_change([10], 10) == 1


@pytest.mark.parametrize(
    "coins",
    list(itertools.permutations([1, 5, 10, 25])),
)
def test_coin_order_does_not_matter(coins):
    assert possible_change(list(coins), 30) == 18


def test_input_list_is_not_mutated():
    coins = [1, 5, 10, 25]
    possible_change(coins, 11)
    assert coins == [1, 5, 10, 25]


def test_repeated_calls_give_same_result():
    coins = [1, 5, 10, 25]
    assert possible_change(coins, 11) == 4
    assert possible_change(coins, 11) == 4


@pytest.mark.parametrize("coins", [[1, 3, 4], [2, 3, 7], [9, 4, 2]])
@pytest.mark.parametrize("total", range(0, 21))
def test_matches_brute_force(coins, total):
    assert possible_change(coins, total) == brute_force_count(coins, total)
