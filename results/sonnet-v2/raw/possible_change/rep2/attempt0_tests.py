import itertools

import pytest

from possible_change import possible_change


def test_spec_example():
    assert possible_change([1, 5, 10, 25], 11) == 4


@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1, 5, 10, 25], 1, 1),
        ([1, 5, 10, 25], 4, 1),
        ([1, 5, 10, 25], 5, 2),
        ([1, 5, 10, 25], 10, 4),
        ([1, 5, 10, 25], 25, 13),
        ([1, 5, 10, 25], 100, 242),
        ([1, 5, 10, 25, 50], 100, 292),
        ([1, 2, 3], 4, 4),
        ([1, 2, 5], 5, 4),
        ([1, 2, 5], 11, 11),
        ([2, 5, 3, 6], 10, 5),
        ([2, 3, 7], 12, 4),
    ],
)
def test_known_counts(coins, total, expected):
    assert possible_change(coins, total) == expected


@pytest.mark.parametrize(
    "coins",
    [[], [1], [5], [1, 5, 10, 25]],
)
def test_zero_total_has_exactly_one_way(coins):
    assert possible_change(coins, 0) == 1


@pytest.mark.parametrize("total", [1, 2, 10, 100])
def test_no_coins_positive_total_has_no_way(total):
    assert possible_change([], total) == 0


@pytest.mark.parametrize(
    "coins, total",
    [
        ([], -1),
        ([1], -1),
        ([1, 5, 10], -5),
        ([3, 7], -100),
    ],
)
def test_negative_total_has_no_way(coins, total):
    assert possible_change(coins, total) == 0


@pytest.mark.parametrize(
    "coins, total",
    [
        ([2], 1),
        ([2], 7),
        ([5, 10], 3),
        ([5, 10], 14),
        ([4, 6], 9),
        ([100], 99),
    ],
)
def test_unreachable_total(coins, total):
    assert possible_change(coins, total) == 0


@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1], 1, 1),
        ([1], 50, 1),
        ([7], 7, 1),
        ([7], 14, 1),
        ([7], 6, 0),
        ([7], 8, 0),
    ],
)
def test_single_coin(coins, total, expected):
    assert possible_change(coins, total) == expected


def test_coin_larger_than_total_is_ignored():
    assert possible_change([1, 100], 5) == 1


def test_first_coin_larger_than_total_does_not_stop_search():
    assert possible_change([100, 1], 5) == 1


def test_last_coin_is_used():
    assert possible_change([10, 3], 3) == 1


@pytest.mark.parametrize(
    "coins", list(itertools.permutations([1, 5, 10, 25]))
)
def test_coin_order_does_not_matter(coins):
    assert possible_change(list(coins), 30) == 18


def test_input_list_is_not_mutated():
    coins = [25, 1, 10, 5]
    possible_change(coins, 30)
    assert coins == [25, 1, 10, 5]


def test_repeated_calls_give_same_result():
    coins = [1, 5, 10, 25]
    first = possible_change(coins, 11)
    second = possible_change(coins, 11)
    assert (first, second) == (4, 4)


def test_accepts_tuple_of_coins():
    assert possible_change((1, 5, 10, 25), 11) == 4


def _brute_force(coins, total):
    ranges = [range(total // coin + 1) for coin in coins]
    return sum(
        1
        for counts in itertools.product(*ranges)
        if sum(n * c for n, c in zip(counts, coins)) == total
    )


@pytest.mark.parametrize("coins", [[2, 3], [3, 5, 7], [1, 4, 6], [9, 2, 5]])
@pytest.mark.parametrize("total", range(0, 21))
def test_matches_brute_force(coins, total):
    assert possible_change(coins, total) == _brute_force(coins, total)
