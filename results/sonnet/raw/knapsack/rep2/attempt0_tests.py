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


def test_single_item_fits():
    assert knapsack(5, [(3, 7)]) == 7


def test_single_item_exact_fit():
    assert knapsack(3, [(3, 7)]) == 7


def test_single_item_too_heavy():
    assert knapsack(2, [(3, 7)]) == 0


def test_single_item_one_over():
    assert knapsack(4, [(5, 9)]) == 0


def test_all_items_fit():
    assert knapsack(100, [(10, 1), (20, 2), (30, 3)]) == 6


def test_all_items_exact_total():
    assert knapsack(60, [(10, 1), (20, 2), (30, 3)]) == 6


def test_choose_best_subset():
    assert knapsack(5, [(4, 10), (3, 6), (2, 5)]) == 11


def test_greedy_ratio_fails():
    assert knapsack(10, [(6, 30), (5, 20), (5, 20)]) == 40


def test_no_item_reuse():
    assert knapsack(10, [(5, 10)]) == 10


def test_item_order_first_item_matters():
    assert knapsack(5, [(5, 10), (1, 1)]) == 10


def test_first_item_used():
    assert knapsack(3, [(3, 8), (4, 100)]) == 8


def test_last_item_used():
    assert knapsack(4, [(5, 1), (4, 9)]) == 9


def test_zero_weight_item():
    assert knapsack(5, [(0, 4), (5, 3)]) == 7


def test_zero_weight_item_zero_capacity():
    # j loop doesn't run when capacity is 0
    assert knapsack(0, [(0, 4)]) == 0


def test_zero_value_items():
    assert knapsack(10, [(1, 0), (2, 0)]) == 0


def test_duplicates():
    assert knapsack(6, [(3, 5), (3, 5), (3, 5)]) == 10


def test_capacity_boundary_minus_one():
    assert knapsack(9, [(5, 5), (5, 5)]) == 5
    assert knapsack(10, [(5, 5), (5, 5)]) == 10


def test_weight_equal_j_boundary():
    assert knapsack(1, [(1, 3), (2, 10)]) == 3


def test_combination_vs_single():
    assert knapsack(7, [(7, 10), (3, 6), (4, 5)]) == 11


@pytest.mark.parametrize(
    "capacity,items",
    [
        (10, [(5, 10), (4, 40), (6, 30), (3, 50)]),
        (15, [(1, 1), (2, 3), (3, 4), (4, 8), (5, 9), (6, 10)]),
        (8, [(2, 3), (3, 4), (4, 5), (5, 6)]),
        (20, [(7, 9), (8, 11), (5, 4), (9, 13), (3, 2)]),
        (1, [(1, 1), (1, 2), (1, 3)]),
        (12, [(12, 1), (6, 3), (6, 3), (1, 1)]),
        (0, []),
        (50, [(10, 60), (20, 100), (30, 120)]),
    ],
)
def test_against_brute_force(capacity, items):
    assert knapsack(capacity, items) == brute(capacity, items)


def test_known_classic():
    assert knapsack(50, [(10, 60), (20, 100), (30, 120)]) == 220


def test_larger_capacity_many_items():
    items = [(i, i * 2) for i in range(1, 11)]
    assert knapsack(55, items) == 110
    assert knapsack(54, items) == 108
