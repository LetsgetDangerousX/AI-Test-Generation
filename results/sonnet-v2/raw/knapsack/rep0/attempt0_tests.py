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


def test_docstring_example():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    assert knapsack(100, items) == 19


def test_empty_items():
    assert knapsack(10, []) == 0


def test_zero_capacity_with_no_items():
    assert knapsack(0, []) == 0


def test_zero_capacity_with_positive_weights():
    assert knapsack(0, [(1, 10), (2, 20)]) == 0


@pytest.mark.parametrize(
    "capacity, expected",
    [(4, 0), (5, 10), (6, 10)],
)
def test_single_item_boundary(capacity, expected):
    assert knapsack(capacity, [(5, 10)]) == expected


@pytest.mark.parametrize(
    "capacity, expected",
    [(0, 0), (1, 2), (2, 3), (3, 5), (4, 6), (5, 7), (6, 9), (7, 9), (100, 9)],
)
def test_each_capacity(capacity, expected):
    assert knapsack(capacity, [(1, 2), (2, 3), (3, 4)]) == expected


def test_capacity_one():
    assert knapsack(1, [(1, 3), (1, 8), (1, 5)]) == 8


def test_item_cannot_be_reused():
    assert knapsack(10, [(3, 5)]) == 5


def test_identical_items_each_used_once():
    assert knapsack(100, [(5, 3), (5, 3), (5, 3)]) == 9


def test_identical_items_limited_by_capacity():
    assert knapsack(10, [(5, 3), (5, 3), (5, 3)]) == 6


def test_all_items_too_heavy():
    assert knapsack(5, [(6, 100), (7, 200)]) == 0


def test_heavy_item_skipped():
    assert knapsack(5, [(2, 3), (6, 100), (3, 4)]) == 7


def test_greedy_by_ratio_is_not_optimal():
    assert knapsack(50, [(10, 60), (20, 100), (30, 120)]) == 220


def test_greedy_by_value_is_not_optimal():
    assert knapsack(10, [(10, 10), (5, 6), (5, 6)]) == 12


@pytest.mark.parametrize(
    "capacity, items, expected",
    [
        (7, [(1, 1), (3, 4), (4, 5), (5, 7)], 9),
        (10, [(5, 10), (4, 40), (6, 30), (3, 50)], 90),
        (5, [(5, 20), (1, 1), (1, 1)], 20),
        (5, [(1, 1), (1, 1), (5, 20)], 20),
        (8, [(3, 10), (5, 20), (7, 25)], 30),
    ],
)
def test_known_cases(capacity, items, expected):
    assert knapsack(capacity, items) == expected


@pytest.mark.parametrize(
    "items",
    list(itertools.permutations([(2, 3), (3, 4), (4, 5), (5, 6)])),
)
def test_order_does_not_matter(items):
    assert knapsack(5, list(items)) == 7


def test_zero_value_items():
    assert knapsack(10, [(2, 0), (3, 0)]) == 0


def test_negative_value_item_is_left_out():
    assert knapsack(10, [(2, -5), (3, 4)]) == 4


def test_float_values():
    assert knapsack(3, [(1, 1.5), (2, 2.25)]) == 3.75


def test_large_capacity():
    assert knapsack(10000, [(5000, 7), (5000, 8), (1, 1)]) == 15


def test_accepts_list_pairs():
    assert knapsack(5, [[2, 3], [3, 4]]) == 7


def test_input_not_mutated():
    items = [(2, 3), (3, 4), (4, 5)]
    original = list(items)
    knapsack(5, items)
    assert items == original


def test_repeated_calls_are_independent():
    assert knapsack(5, [(5, 100)]) == 100
    assert knapsack(5, [(5, 1)]) == 1


@pytest.mark.parametrize("seed", range(50))
def test_matches_brute_force(seed):
    rng = random.Random(seed)
    items = [
        (rng.randint(1, 15), rng.randint(0, 30))
        for _ in range(rng.randint(1, 9))
    ]
    capacity = rng.randint(0, 40)
    assert knapsack(capacity, items) == brute_force(capacity, items)
