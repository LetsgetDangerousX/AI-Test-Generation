import pytest
from knapsack import knapsack


def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


def test_empty_items():
    assert knapsack(10, []) == 0


def test_zero_capacity():
    assert knapsack(0, [(1, 5), (2, 6)]) == 0


def test_no_items_fit():
    assert knapsack(5, [(6, 100), (10, 50)]) == 0


def test_single_item_fits():
    assert knapsack(5, [(3, 7)]) == 7


def test_single_item_exact_capacity():
    assert knapsack(5, [(5, 7)]) == 7


def test_single_item_too_heavy_by_one():
    assert knapsack(4, [(5, 7)]) == 0


def test_all_items_fit():
    assert knapsack(10, [(1, 1), (2, 2), (3, 3)]) == 6


def test_all_items_exact_total_weight():
    assert knapsack(6, [(1, 1), (2, 2), (3, 3)]) == 6


def test_choose_best_subset():
    # capacity 50: items 2+3 = 220 beats 1+2 = 160
    assert knapsack(50, [(10, 60), (20, 100), (30, 120)]) == 220


def test_greedy_by_ratio_fails():
    # greedy by ratio picks (6,7)... optimal is two 5s = 10 value
    assert knapsack(10, [(6, 7), (5, 5), (5, 5)]) == 10


def test_item_not_reused():
    assert knapsack(10, [(2, 3)]) == 3


def test_order_independence():
    items = [(5, 10), (4, 40), (6, 30), (3, 50)]
    assert knapsack(10, items) == 90
    assert knapsack(10, list(reversed(items))) == 90


def test_classic_example():
    assert knapsack(7, [(1, 1), (3, 4), (4, 5), (5, 7)]) == 9


def test_zero_value_items():
    assert knapsack(10, [(2, 0), (3, 0)]) == 0


def test_zero_weight_item():
    assert knapsack(5, [(0, 9), (5, 1)]) == 10


def test_first_item_used():
    assert knapsack(3, [(3, 10), (2, 4), (2, 4)]) == 10


def test_last_item_used():
    assert knapsack(3, [(2, 4), (2, 4), (3, 10)]) == 10


def test_capacity_boundary_last_unit():
    assert knapsack(9, [(4, 5), (5, 6)]) == 11
    assert knapsack(8, [(4, 5), (5, 6)]) == 6


def test_duplicate_items_each_once():
    assert knapsack(6, [(3, 5), (3, 5), (3, 5)]) == 10


def test_many_light_items():
    assert knapsack(5, [(1, 1)] * 10) == 5


def test_larger_value_with_weight_tradeoff():
    assert knapsack(10, [(5, 10), (4, 40), (6, 30), (3, 50)]) == 90


def test_negative_capacity_returns_zero():
    assert knapsack(-1, [(1, 5)]) == 0
