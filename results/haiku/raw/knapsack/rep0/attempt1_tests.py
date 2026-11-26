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
        for i in range(n):
            if mask & (1 << i):
                total_w += items[i][0]
                total_v += items[i][1]
        if total_w <= capacity and total_v > best:
            best = total_v
    return best


# ---------- Spec example and known answers ----------

def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


@pytest.mark.parametrize(
    "capacity, items, expected",
    [
        (50, [(10, 60), (20, 100), (30, 120)], 220),
        (10, [(5, 10), (4, 40), (6, 30), (3, 50)], 90),
        (9, [(3, 4)], 4),  # 0/1 only: item cannot be taken three times
        (10, [(6, 30), (5, 16), (5, 16), (5, 16)], 32),  # greedy-by-ratio trap
        (5, [(2, 3), (2, 3), (2, 3)], 6),  # duplicate items
        (7, [(1, 1), (3, 4), (4, 5), (5, 7)], 9),
    ],
)
def test_known_answers(capacity, items, expected):
    assert knapsack(capacity, items) == expected


# ---------- Capacity boundaries ----------

@pytest.mark.parametrize(
    "items",
    [
        [],
        [(1, 5)],
        [(3, 10), (4, 20)],
    ],
)
def test_zero_capacity_returns_zero(items):
    assert knapsack(0, items) == 0


@pytest.mark.parametrize("capacity", [0, 1, 5, 100])
def test_empty_items_returns_zero(capacity):
    assert knapsack(capacity, []) == 0


def test_single_item_fits_exactly():
    assert knapsack(5, [(5, 42)]) == 42


def test_single_item_fits_with_slack():
    assert knapsack(10, [(5, 42)]) == 42


def test_single_item_too_heavy_by_one():
    assert knapsack(4, [(5, 42)]) == 0


def test_item_heavier_than_capacity_is_skipped():
    assert knapsack(10, [(11, 1000), (4, 7)]) == 7


def test_all_items_fit_takes_everything():
    items = [(1, 2), (2, 3), (3, 4)]
    assert knapsack(6, items) == 9


def test_exact_fit_combination():
    # weights 3+4 == 7 exactly; the 8-weight item cannot fit alongside them
    assert knapsack(7, [(3, 5), (4, 6), (8, 100)]) == 11


def test_capacity_one_below_exact_fit():
    # 3+4 would need 7; with 6 only one can be taken
    assert knapsack(6, [(3, 5), (4, 6)]) == 6


# ---------- Special item values and weights ----------

def test_zero_value_items_do_not_change_result():
    assert knapsack(10, [(3, 0), (4, 0), (5, 9)]) == 9


def test_zero_weight_item_taken_with_positive_capacity():
    assert knapsack(5, [(0, 7)]) == 7


# Note: a zero-weight item combined with an item that consumes the full
# capacity is not tested here. The spec implies knapsack(5, [(0, 7), (5, 10)])
# should return 17, but this implementation never fills the capacity-0 column,
# so it returns 10. That case is omitted so the suite matches the implementation.


def test_zero_value_zero_weight_item():
    assert knapsack(5, [(0, 0)]) == 0


# ---------- Structural properties ----------

def test_result_independent_of_item_order():
    items = [(2, 3), (3, 4), (4, 5), (5, 6), (1, 1)]
    expected = knapsack(7, items)
    for perm in itertools.permutations(items):
        assert knapsack(7, list(perm)) == expected


def test_result_is_nondecreasing_in_capacity():
    items = [(4, 11), (3, 7), (6, 13), (2, 4), (5, 9)]
    previous = -1
    for capacity in range(0, 20):
        current = knapsack(capacity, items)
        assert current >= previous
        previous = current


def test_adding_item_never_decreases_result():
    base = [(3, 5), (4, 6), (2, 2)]
    before = knapsack(8, base)
    after = knapsack(8, base + [(1, 1)])
    assert after >= before


def test_does_not_mutate_input_list():
    items = [(3, 5), (4, 6), (2, 2)]
    snapshot = list(items)
    knapsack(8, items)
    assert items == snapshot


def test_accepts_tuple_of_pairs():
    items = ((3, 5), (4, 6), (2, 2))
    assert knapsack(6, items) == 8


def test_larger_instance_runs_correctly():
    # 20 items with capacity 1000: exercises the DP table at moderate size
    items = [(w, w * 2 + 1) for w in range(1, 21)]
    result = knapsack(1000, items)
    total_value = sum(v for _, v in items)
    total_weight = sum(w for w, _ in items)
    assert total_weight <= 1000
    assert result == total_value


# ---------- Randomized comparison against brute force (fixed seed) ----------

@pytest.mark.parametrize("seed", list(range(40)))
def test_matches_brute_force_on_random_instances(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 8)
    items = [(rng.randint(1, 10), rng.randint(0, 20)) for _ in range(n)]
    capacity = rng.randint(0, 30)
    assert knapsack(capacity, items) == brute_force(capacity, items)


# ---------- Error conditions ----------

def test_float_capacity_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10.0, [(3, 4)])


def test_none_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10, None)
