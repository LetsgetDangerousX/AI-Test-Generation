import itertools
import random

import pytest

from possible_change import possible_change


def brute_force_count(coins, total):
    """Independent reference: enumerate every count vector and keep those summing to total."""
    if total < 0:
        return 0
    ranges = [range(total // c + 1) for c in coins]
    count = 0
    for combo in itertools.product(*ranges):
        if sum(n * c for n, c in zip(combo, coins)) == total:
            count += 1
    return count


def dp_count(coins, total):
    """Independent reference: classic iterative coin-change DP."""
    if total < 0:
        return 0
    ways = [1] + [0] * total
    for c in coins:
        for v in range(c, total + 1):
            ways[v] += ways[v - c]
    return ways[total]


def _seeded_cases(seed, count, max_total, max_coin, max_k):
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        k = rng.randint(1, max_k)
        coins = rng.sample(range(1, max_coin + 1), k)
        total = rng.randint(0, max_total)
        cases.append((coins, total))
    return cases


# --- Spec example -----------------------------------------------------------

def test_spec_example_eleven_cents():
    assert possible_change([1, 5, 10, 25], 11) == 4


# --- Known exact values -----------------------------------------------------

@pytest.mark.parametrize(
    "coins, total, expected",
    [
        ([1], 0, 1),
        ([1], 1, 1),
        ([1], 7, 1),
        ([2], 3, 0),
        ([2], 4, 1),
        ([5], 3, 0),
        ([5], 15, 1),
        ([7], 7, 1),
        ([100], 1, 0),
        ([3, 7], 1, 0),
        ([2, 3], 1, 0),
        ([1, 2], 4, 3),
        ([1, 2], 5, 3),
        ([1, 2], 6, 4),
        ([1, 2], 200, 101),
        ([1, 2, 3], 4, 4),
        ([1, 2, 3], 6, 7),
        ([2, 5, 3, 6], 10, 5),
        ([1, 5, 10, 25], 100, 242),
    ],
)
def test_known_values(coins, total, expected):
    assert possible_change(coins, total) == expected


# --- Coin order must not matter --------------------------------------------

@pytest.mark.parametrize(
    "coins",
    [
        [25, 10, 5, 1],
        [5, 10, 1, 25],
        [10, 25, 1, 5],
    ],
)
def test_coin_order_does_not_change_result(coins):
    assert possible_change(coins, 11) == 4


# --- Zero and empty boundaries ---------------------------------------------

@pytest.mark.parametrize("coins", [[], [1], [1, 5, 10, 25], [7, 3]])
def test_zero_total_always_one(coins):
    assert possible_change(coins, 0) == 1


@pytest.mark.parametrize("total", [1, 2, 25])
def test_empty_coins_positive_total_is_zero(total):
    assert possible_change([], total) == 0


# --- Negative totals --------------------------------------------------------

@pytest.mark.parametrize("coins", [[], [1], [1, 5, 10, 25], [2, 3]])
@pytest.mark.parametrize("total", [-1, -5, -100])
def test_negative_total_is_zero(coins, total):
    assert possible_change(coins, total) == 0


# --- Boundary: coin equal to, or larger than, total -------------------------

@pytest.mark.parametrize("coin", [1, 2, 7, 50])
def test_single_coin_equal_to_total_is_one(coin):
    assert possible_change([coin], coin) == 1


@pytest.mark.parametrize("coin, total", [(2, 1), (5, 4), (100, 99)])
def test_coin_larger_than_total_gives_zero(coin, total):
    assert possible_change([coin], total) == 0


# --- Unit coin: exactly one way for every total -----------------------------

@pytest.mark.parametrize("total", range(0, 30))
def test_unit_coin_always_one_way(total):
    assert possible_change([1], total) == 1


# --- Two coins 1 and 2: floor(n/2) + 1 ways ---------------------------------

@pytest.mark.parametrize("total", range(0, 30))
def test_ones_and_twos_formula(total):
    assert possible_change([1, 2], total) == total // 2 + 1


# --- Return type ------------------------------------------------------------

def test_returns_int_type():
    result = possible_change([1, 5, 10, 25], 11)
    assert type(result) is int


# --- Input must not be mutated ----------------------------------------------

def test_input_list_not_mutated():
    coins = [1, 5, 10, 25]
    original = list(coins)
    possible_change(coins, 11)
    assert coins == original


# --- Repeatability ----------------------------------------------------------

def test_repeated_calls_are_consistent():
    results = [possible_change([1, 5, 10, 25], 11) for _ in range(3)]
    assert results == [4, 4, 4]


# --- Seeded randomized cross-checks against independent references ----------

@pytest.mark.parametrize(
    "coins, total",
    _seeded_cases(seed=20240601, count=40, max_total=20, max_coin=10, max_k=4),
)
def test_matches_brute_force_enumeration(coins, total):
    assert possible_change(coins, total) == brute_force_count(coins, total)


@pytest.mark.parametrize(
    "coins, total",
    _seeded_cases(seed=987654, count=25, max_total=40, max_coin=12, max_k=4),
)
def test_matches_dp_reference(coins, total):
    assert possible_change(coins, total) == dp_count(coins, total)
