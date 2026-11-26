import random
from itertools import permutations

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    """Reference answer: try every subset of items (only for small inputs)."""
    n = len(items)
    best = 0
    for mask in range(1 << n):
        total_w = 0
        total_v = 0
        for i in range(n):
            if mask >> i & 1:
                total_w += items[i][0]
                total_v += items[i][1]
        if total_w <= capacity and total_v > best:
            best = total_v
    return best


# ---------- Spec example and classic textbook cases ----------

def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


def test_classic_small_instance():
    items = [(2, 3), (3, 4), (4, 5), (5, 6)]
    assert knapsack(5, items) == 7


def test_greedy_by_ratio_is_not_optimal():
    # Greedy by value/weight ratio would take 10 and 20 for 160;
    # the optimal 0/1 choice is 20 + 30 for 220.
    items = [(10, 60), (20, 100), (30, 120)]
    assert knapsack(50, items) == 220


def test_prefers_two_items_over_one_high_value_item():
    items = [(10, 10), (6, 6), (6, 6)]
    assert knapsack(12, items) == 12


# ---------- Empty and trivial inputs ----------

@pytest.mark.parametrize("capacity", [0, 1, 10, 1000])
def test_no_items_returns_zero(capacity):
    assert knapsack(capacity, []) == 0


def test_zero_capacity_with_positive_weight_items_returns_zero():
    assert knapsack(0, [(1, 10), (2, 20), (3, 30)]) == 0


def test_single_item_that_fits():
    assert knapsack(10, [(4, 7)]) == 7


def test_single_item_too_heavy_is_ignored():
    assert knapsack(5, [(10, 100)]) == 0


# ---------- Boundary values ----------

def test_exact_fit_single_item():
    assert knapsack(5, [(5, 7)]) == 7


def test_one_over_capacity_excludes_item():
    assert knapsack(4, [(5, 7)]) == 0


def test_capacity_equal_to_total_weight_takes_everything():
    items = [(1, 2), (2, 3), (3, 4)]
    assert knapsack(6, items) == 9


def test_capacity_one_less_than_total_weight():
    items = [(1, 2), (2, 3), (3, 4)]
    # Best subset within weight 5 is {2,3}: value 7
    assert knapsack(5, items) == 7


def test_capacity_far_exceeding_total_weight_takes_everything():
    items = [(3, 4), (5, 6), (7, 8)]
    assert knapsack(1000, items) == 18


def test_capacity_one_with_unit_weights():
    assert knapsack(1, [(1, 4), (1, 9), (1, 2)]) == 9


# ---------- Duplicates and ties ----------

def test_duplicate_items_are_independent_choices():
    assert knapsack(10, [(5, 3), (5, 3), (5, 3)]) == 6


def test_identical_items_capacity_fits_only_one():
    assert knapsack(4, [(5, 3), (5, 3)]) == 0


def test_tie_in_value_returns_same_value():
    items = [(3, 5), (3, 5)]
    assert knapsack(3, items) == 5


# ---------- Negative values are never worth taking ----------

def test_only_negative_value_items_returns_zero():
    assert knapsack(10, [(2, -5), (3, -1)]) == 0


def test_negative_value_item_not_taken_alongside_positive():
    items = [(2, -5), (3, 4)]
    assert knapsack(10, items) == 4


# ---------- Ordering and input-form invariance ----------

@pytest.mark.parametrize("perm", list(permutations([(2, 3), (3, 4), (4, 5)])))
def test_result_independent_of_item_order(perm):
    # Optimal within capacity 6: {2,4} weight 6 value 8 beats {2,3} value 7.
    assert knapsack(6, list(perm)) == 8


def test_list_pairs_accepted_same_as_tuples():
    as_tuples = [(10, 60), (20, 100), (30, 120)]
    as_lists = [[10, 60], [20, 100], [30, 120]]
    assert knapsack(50, as_lists) == knapsack(50, as_tuples) == 220


def test_input_items_not_mutated():
    items = [(2, 3), (3, 4), (4, 5)]
    snapshot = list(items)
    knapsack(6, items)
    assert items == snapshot


def test_repeated_calls_are_independent():
    items = [(10, 60), (20, 100), (30, 120)]
    first = knapsack(50, items)
    second = knapsack(50, items)
    third = knapsack(10, items)
    assert first == second == 220
    assert third == 60


# ---------- Error conditions ----------

def test_float_capacity_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(5.5, [(1, 1)])


def test_items_none_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(5, None)


# ---------- Cross-check against brute force (fixed seed) ----------

def test_matches_brute_force_on_random_small_instances():
    rng = random.Random(20240601)
    for case in range(200):
        n = rng.randint(0, 8)
        capacity = rng.randint(0, 25)
        items = [(rng.randint(1, 15), rng.randint(-5, 50)) for _ in range(n)]
        expected = brute_force(capacity, items)
        actual = knapsack(capacity, items)
        assert actual == expected, f"case {case}: capacity={capacity}, items={items}"


# ---------- Moderate size (stays fast) ----------

def test_moderate_size_instance_completes_and_is_correct():
    # Items are all weight 2 with value 1; capacity 40 fits exactly 20 of them.
    items = [(2, 1)] * 30
    assert knapsack(40, items) == 20
