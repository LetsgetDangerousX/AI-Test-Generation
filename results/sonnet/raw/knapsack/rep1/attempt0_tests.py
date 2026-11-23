import itertools
import pytest
from knapsack import knapsack


def brute(capacity, items):
    best = 0
    for r in range(len(items) + 1):
        for combo in itertools.combinations(items, r):
            if sum(w for w, _ in combo) <= capacity:
                best = max(best, sum(v for _, v in combo))
    return best


def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


def test_empty_items():
    assert knapsack(10, []) == 0


def test_zero_capacity():
    assert knapsack(0, [(1, 5), (2, 6)]) == 0


def test_zero_capacity_empty():
    assert knapsack(0, []) == 0


def test_single_item_fits():
    assert knapsack(5, [(3, 7)]) == 7


def test_single_item_exact_fit():
    assert knapsack(3, [(3, 7)]) == 7


def test_single_item_too_heavy():
    assert knapsack(2, [(3, 7)]) == 0


def test_all_fit():
    assert knapsack(100, [(1, 1), (2, 2), (3, 3)]) == 6


def test_exact_capacity_two_items():
    assert knapsack(5, [(2, 3), (3, 4)]) == 7


def test_one_over_capacity():
    assert knapsack(4, [(2, 3), (3, 4)]) == 4


def test_choose_best_not_greedy():
    # greedy by ratio picks (5,10) then nothing; optimal is two items of 5 weight
    assert knapsack(10, [(6, 13), (5, 10), (5, 10)]) == 20


def test_item_not_reusable():
    assert knapsack(10, [(1, 10)]) == 10


def test_zero_weight_item():
    assert knapsack(5, [(0, 4), (5, 3)]) == 7


def test_zero_weight_item_zero_capacity():
    # capacity 0: loop doesn't run, result is 0
    assert knapsack(0, [(0, 4)]) == 0


def test_zero_value_items():
    assert knapsack(10, [(2, 0), (3, 0)]) == 0


def test_order_independent():
    items = [(5, 4), (4, 5), (3, 3), (2, 6)]
    assert knapsack(9, items) == knapsack(9, list(reversed(items)))
    assert knapsack(9, items) == 15


def test_first_item_used():
    assert knapsack(4, [(4, 9), (2, 3), (2, 3)]) == 9


def test_last_item_used():
    assert knapsack(4, [(2, 3), (2, 3), (4, 10)]) == 10


def test_duplicate_items():
    assert knapsack(6, [(3, 5), (3, 5), (3, 5)]) == 10


def test_capacity_larger_than_total():
    assert knapsack(1000, [(10, 1), (20, 2)]) == 3


def test_heavy_first_item_does_not_block():
    assert knapsack(5, [(10, 100), (5, 1)]) == 1


@pytest.mark.parametrize("capacity", range(0, 16))
def test_against_bruteforce(capacity):
    items = [(3, 4), (4, 5), (2, 3), (5, 8), (1, 1), (6, 9)]
    assert knapsack(capacity, items) == brute(capacity, items)


@pytest.mark.parametrize(
    "capacity,items",
    [
        (10, [(5, 6), (4, 5), (6, 8)]),
        (7, [(1, 1), (3, 4), (4, 5), (5, 7)]),
        (8, [(2, 2), (2, 2), (4, 7), (5, 6)]),
        (15, [(12, 4), (2, 2), (1, 1), (1, 2), (4, 10)]),
    ],
)
def test_misc_against_bruteforce(capacity, items):
    assert knapsack(capacity, items) == brute(capacity, items)


def test_known_values():
    assert knapsack(50, [(10, 60), (20, 100), (30, 120)]) == 220
