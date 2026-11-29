import itertools
import random

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    best = 0
    for size in range(len(items) + 1):
        for combo in itertools.combinations(items, size):
            if sum(w for w, _ in combo) <= capacity:
                best = max(best, sum(v for _, v in combo))
    return best


def test_spec_example():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    assert knapsack(100, items) == 19


@pytest.mark.parametrize("capacity", [0, 1, 10, 100])
def test_no_items(capacity):
    assert knapsack(capacity, []) == 0


def test_zero_capacity_with_items():
    assert knapsack(0, [(1, 10), (2, 20)]) == 0


@pytest.mark.parametrize(
    "capacity, expected",
    [
        (1, 0),
        (4, 0),
        (5, 7),
        (6, 7),
        (50, 7),
    ],
)
def test_single_item_boundaries(capacity, expected):
    assert knapsack(capacity, [(5, 7)]) == expected


def test_capacity_one_with_unit_item():
    assert knapsack(1, [(1, 9)]) == 9


def test_all_items_too_heavy():
    assert knapsack(5, [(6, 10), (7, 20), (100, 30)]) == 0


@pytest.mark.parametrize(
    "capacity, expected",
    [
        (5, 12),
        (6, 12),
        (7, 12),
    ],
)
def test_all_items_around_total_weight(capacity, expected):
    items = [(1, 3), (2, 4), (2, 5)]
    assert knapsack(capacity, items) == expected


def test_one_short_of_total_weight_drops_least_valuable():
    assert knapsack(4, [(1, 3), (2, 4), (2, 5)]) == 9


def test_each_item_used_at_most_once():
    assert knapsack(10, [(2, 5)]) == 5


def test_no_repetition_with_several_items():
    assert knapsack(10, [(1, 10), (5, 1)]) == 11


def test_identical_items_are_distinct():
    assert knapsack(6, [(2, 5), (2, 5), (2, 5)]) == 15


def test_identical_items_limited_by_capacity():
    assert knapsack(5, [(2, 5), (2, 5), (2, 5)]) == 10


def test_first_item_is_considered():
    assert knapsack(5, [(5, 100), (1, 1), (1, 1)]) == 100


def test_last_item_is_considered():
    assert knapsack(5, [(1, 1), (1, 1), (5, 100)]) == 100


def test_greedy_by_ratio_is_not_optimal():
    assert knapsack(50, [(10, 60), (20, 100), (30, 120)]) == 220


def test_greedy_by_value_is_not_optimal():
    assert knapsack(10, [(10, 10), (5, 6), (5, 6)]) == 12


def test_greedy_by_lightest_is_not_optimal():
    assert knapsack(10, [(1, 1), (2, 2), (10, 50)]) == 50


def test_best_choice_leaves_capacity_unused():
    assert knapsack(10, [(6, 30), (5, 14), (5, 14)]) == 30


@pytest.mark.parametrize(
    "order",
    list(itertools.permutations([(2, 3), (3, 4), (4, 5), (5, 6)])),
)
def test_item_order_does_not_matter(order):
    assert knapsack(5, list(order)) == 7


def test_large_values():
    assert knapsack(3, [(1, 10**12), (2, 10**12), (3, 10**12)]) == 2 * 10**12


def test_float_values():
    assert knapsack(3, [(1, 1.5), (2, 2.25), (3, 3.0)]) == 3.75


def test_zero_value_items():
    assert knapsack(5, [(1, 0), (2, 0)]) == 0


def test_accepts_list_pairs():
    assert knapsack(5, [[2, 3], [3, 4]]) == 7


def test_input_is_not_mutated():
    items = [(3, 4), (2, 3), (4, 5)]
    original = list(items)
    knapsack(5, items)
    assert items == original


def test_repeated_calls_are_independent():
    assert knapsack(5, [(5, 100)]) == 100
    assert knapsack(5, [(5, 1)]) == 1


@pytest.mark.parametrize("seed", range(40))
def test_matches_brute_force(seed):
    rng = random.Random(seed)
    items = [
        (rng.randint(1, 15), rng.randint(0, 30))
        for _ in range(rng.randint(1, 9))
    ]
    capacity = rng.randint(0, 40)
    assert knapsack(capacity, items) == brute_force(capacity, items)
