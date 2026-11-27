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


@pytest.mark.parametrize("total", [1, 2, 10, 100])
def test_no_coins_positive_total_has_no_ways(total):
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
def test_negative_total_has_no_ways(coins, total):
    assert possible_change(coins, total) == 0


@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1], 1, 1),
        ([1], 7, 1),
        ([5], 4, 0),
        ([5], 5, 1),
        ([5], 6, 0),
        ([5], 15, 1),
        ([2], 3, 0),
        ([2], 8, 1),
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
        ([2, 3], 1, 0),
        ([2, 3], 5, 1),
        ([2, 3], 6, 2),
        ([2, 3], 7, 1),
        ([1, 2, 3], 4, 4),
        ([1, 2, 5], 5, 4),
        ([2, 5, 3, 6], 10, 5),
        ([5, 10], 3, 0),
        ([3, 7], 11, 0),
        ([1, 5, 10, 25], 4, 1),
        ([1, 5, 10, 25], 5, 2),
        ([1, 5, 10, 25], 10, 4),
        ([1, 5, 10, 25], 25, 13),
        ([1, 5, 10, 25], 100, 242),
        ([1, 5, 10, 25, 50], 100, 292),
    ],
)
def test_known_counts(coins, total, expected):
    assert possible_change(coins, total) == expected


def test_coin_larger_than_total_is_ignored():
    assert possible_change([100, 1, 2], 4) == 3


def test_only_coins_larger_than_total():
    assert possible_change([10, 20], 5) == 0


@pytest.mark.parametrize(
    "coins",
    [list(p) for p in itertools.permutations([1, 5, 10, 25])],
)
def test_coin_order_does_not_matter(coins):
    assert possible_change(coins, 30) == 18


@pytest.mark.parametrize("coins", [[1, 2, 5], [2, 3, 7], [4, 6, 9]])
@pytest.mark.parametrize("total", range(0, 21))
def test_matches_brute_force(coins, total):
    assert possible_change(coins, total) == brute_force_count(coins, total)


def test_input_list_is_not_mutated():
    coins = [25, 1, 10, 5]
    possible_change(coins, 30)
    assert coins == [25, 1, 10, 5]


def test_repeated_calls_give_same_result():
    coins = [1, 5, 10, 25]
    assert possible_change(coins, 11) == 4
    assert possible_change(coins, 11) == 4
