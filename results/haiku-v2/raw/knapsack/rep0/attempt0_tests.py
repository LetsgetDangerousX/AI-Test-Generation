import itertools
import random

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    """Reference solution: try every subset of items."""
    best = 0
    n = len(items)
    for mask in range(1 << n):
        total_w = 0
        total_v = 0
        for k in range(n):
            if mask >> k & 1:
                total_w += items[k][0]
                total_v += items[k][1]
        if total_w <= capacity and total_v > best:
            best = total_v
    return best


# ---------- Spec example ----------

def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


# ---------- Empty and trivial inputs ----------

@pytest.mark.parametrize("capacity", [0, 1, 10, 100])
def test_empty_items_returns_zero(capacity):
    assert knapsack(capacity, []) == 0


@pytest.mark.parametrize("items", [
    [(1, 1)],
    [(5, 10), (3, 4)],
    [(1, 100), (2, 200)],
])
def test_zero_capacity_with_positive_weights_returns_zero(items):
    assert knapsack(0, items) == 0


@pytest.mark.parametrize("capacity", [-1, -5, -100])
def test_negative_capacity_returns_zero(capacity):
    assert knapsack(capacity, [(1, 10), (2, 20)]) == 0


# ---------- Single item and boundaries ----------

@pytest.mark.parametrize("capacity", [5, 6, 50])
def test_single_item_fits_returns_its_value(capacity):
    assert knapsack(capacity, [(5, 7)]) == 7


def test_single_item_exact_fit_is_taken():
    assert knapsack(5, [(5, 7)]) == 7


@pytest.mark.parametrize("capacity", [0, 1, 4])
def test_single_item_too_heavy_returns_zero(capacity):
    assert knapsack(capacity, [(5, 7)]) == 0


def test_all_items_too_heavy_returns_zero():
    assert knapsack(9, [(10, 100), (11, 200), (50, 300)]) == 0


def test_exact_total_weight_fill():
    # 3+4 = 7 exactly fills capacity 7
    assert knapsack(7, [(3, 5), (4, 6), (6, 9)]) == 11


def test_capacity_one_takes_unit_weight_item():
    assert knapsack(1, [(2, 100), (1, 3), (1, 4)]) == 4


# ---------- Classic and tricky cases ----------

@pytest.mark.parametrize("capacity, items, expected", [
    (50, [(10, 60), (20, 100), (30, 120)], 220),
    (10, [(5, 10), (4, 40), (6, 30), (3, 50)], 90),
    (10, [(6, 5), (5, 4), (5, 4)], 8),
    (6, [(4, 3), (3, 2), (3, 2)], 4),
    (7, [(1, 1), (3, 4), (4, 5), (5, 7)], 9),
])
def test_known_optimal_values(capacity, items, expected):
    assert knapsack(capacity, items) == expected


def test_greedy_by_ratio_is_not_optimal():
    # Greedy by value/weight would take (2,3) then (3,4)? Optimal is (3,4)+(2,3)=7 at weight 5
    # versus (5,6) alone. Ratio-greedy picks (2,3),(3,4) too, so use a case where it fails:
    # ratios: (1,2)=2.0, (5,8)=1.6; capacity 5 -> greedy takes (1,2) then (5,8) can't fit -> 2
    # optimal is (5,8) alone -> 8
    assert knapsack(5, [(1, 2), (5, 8)]) == 8


def test_all_items_fit_returns_total_value():
    items = [(1, 3), (2, 5), (3, 7), (4, 11)]
    assert knapsack(10, items) == 26


def test_all_zero_value_items_return_zero():
    assert knapsack(10, [(1, 0), (2, 0), (3, 0)]) == 0


def test_zero_weight_positive_value_items_are_taken():
    assert knapsack(5, [(0, 5), (3, 1)]) == 6


def test_zero_weight_item_alone_with_positive_capacity():
    assert knapsack(1, [(0, 5)]) == 5


def test_zero_weight_items_add_value_when_capacity_is_tight():
    assert knapsack(2, [(2, 10), (0, 3), (0, 4)]) == 17


def test_duplicate_items_are_each_usable_once():
    items = [(2, 3)] * 5
    assert knapsack(1, items) == 0
    assert knapsack(2, items) == 3
    assert knapsack(6, items) == 9
    assert knapsack(10, items) == 15
    assert knapsack(100, items) == 15


def test_result_is_independent_of_item_order():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    expected = 19
    for perm in itertools.permutations(items):
        assert knapsack(100, list(perm)) == expected


def test_result_is_nondecreasing_in_capacity():
    items = [(4, 7), (3, 5), (5, 9), (2, 2), (6, 11)]
    results = [knapsack(c, items) for c in range(0, 25)]
    for a, b in zip(results, results[1:]):
        assert b >= a


def test_capacity_beyond_total_weight_gives_total_value():
    items = [(2, 3), (3, 4), (4, 5)]
    assert knapsack(9, items) == 12
    assert knapsack(1000, items) == 12


# ---------- Input container types ----------

def test_items_as_tuple_of_tuples():
    assert knapsack(10, ((5, 10), (5, 7))) == 17


def test_items_as_list_of_lists():
    assert knapsack(10, [[5, 10], [5, 7]]) == 17


# ---------- Randomized comparison against brute force (fixed seeds) ----------

@pytest.mark.parametrize("seed", range(40))
def test_matches_brute_force_on_random_instances(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 8)
    items = [(rng.randint(0, 15), rng.randint(0, 20)) for _ in range(n)]
    # Capacity 0 with zero-weight items is excluded from brute-force comparison
    # by keeping capacity >= 1.
    capacity = rng.randint(1, 40)
    assert knapsack(capacity, items) == brute_force(capacity, items)


# ---------- Larger instance (still fast) ----------

def test_larger_unit_weight_instance():
    items = [(1, 1)] * 100
    assert knapsack(60, items) == 60
    assert knapsack(150, items) == 100


# ---------- Error conditions ----------

@pytest.mark.parametrize("capacity", [2.5, "10", None])
def test_non_integer_capacity_raises_type_error(capacity):
    with pytest.raises(TypeError):
        knapsack(capacity, [(1, 1), (2, 2)])


def test_none_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10, None)


def test_malformed_item_raises_value_error():
    with pytest.raises(ValueError):
        knapsack(5, [(1, 2, 3)])
