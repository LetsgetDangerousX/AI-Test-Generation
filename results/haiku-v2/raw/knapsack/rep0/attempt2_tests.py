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


def reference_dp(capacity, items):
    """Independent 1-D DP reference. Valid for strictly positive weights.

    Randomized comparisons use positive weights only; zero-weight items are
    covered by the deterministic tests below.
    """
    if capacity < 0:
        return 0
    best = [0] * (capacity + 1)
    for w, v in items:
        for c in range(capacity, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    return best[capacity]


# ---------- Spec example ----------

def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


# ---------- Empty and trivial inputs ----------

@pytest.mark.parametrize("capacity", [0, 1, 10, 100, 10**6])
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


def test_one_less_than_weight_is_not_taken():
    assert knapsack(4, [(5, 100)]) == 0
    assert knapsack(5, [(5, 100)]) == 100


def test_all_items_too_heavy_returns_zero():
    assert knapsack(9, [(10, 100), (11, 200), (50, 300)]) == 0


def test_exact_total_weight_fill():
    # 3+4 = 7 exactly fills capacity 7
    assert knapsack(7, [(3, 5), (4, 6), (6, 9)]) == 11


def test_capacity_equal_to_total_weight_takes_everything():
    items = [(2, 3), (3, 4), (4, 5)]
    assert knapsack(9, items) == 12


def test_capacity_one_takes_unit_weight_item():
    assert knapsack(1, [(2, 100), (1, 3), (1, 4)]) == 4


def test_heavy_item_skipped_for_two_lighter_ones():
    # Heavy (10, 15) alone = 15; (5,8)+(4,7) has weight 9 and value 15.
    # Both options give 15, so the answer is 15.
    assert knapsack(10, [(10, 15), (5, 8), (4, 7)]) == 15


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
    # Ratio greedy takes (1,2) first (ratio 2.0), leaving no room for (5,8).
    # The optimum is (5,8) alone, value 8.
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


def test_value_zero_item_never_changes_result():
    base = [(3, 7), (4, 9), (5, 11)]
    for c in range(0, 15):
        assert knapsack(c, base + [(2, 0)]) == knapsack(c, base)


# ---------- Ordering and structural invariants ----------

def test_result_is_independent_of_item_order():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    for perm in itertools.permutations(items):
        assert knapsack(100, list(perm)) == 19


def test_result_is_nondecreasing_in_capacity():
    items = [(4, 7), (3, 5), (5, 9), (2, 2), (6, 11)]
    results = [knapsack(c, items) for c in range(0, 25)]
    for a, b in zip(results, results[1:]):
        assert b >= a


def test_adding_an_item_never_decreases_result():
    items = [(4, 7), (3, 5), (5, 9)]
    extra = (2, 6)
    for c in range(0, 16):
        assert knapsack(c, items + [extra]) >= knapsack(c, items)


def test_scaling_weights_and_capacity_preserves_result():
    items = [(3, 5), (4, 6), (5, 9), (2, 3)]
    for c in range(0, 15):
        scaled = [(w * 7, v) for w, v in items]
        assert knapsack(c * 7, scaled) == knapsack(c, items)


def test_scaling_values_scales_result():
    items = [(3, 5), (4, 6), (5, 9), (2, 3)]
    for c in range(0, 15):
        doubled = [(w, v * 2) for w, v in items]
        assert knapsack(c, doubled) == 2 * knapsack(c, items)


def test_capacity_beyond_total_weight_gives_total_value():
    items = [(2, 3), (3, 4), (4, 5)]
    assert knapsack(1000, items) == 12


# ---------- Input container types ----------

def test_items_as_tuple_of_tuples():
    assert knapsack(10, ((5, 10), (5, 7))) == 17


def test_items_as_list_of_lists():
    assert knapsack(10, [[5, 10], [5, 7]]) == 17


def test_items_as_generator_free_iterable_of_pairs_is_accepted():
    assert knapsack(10, [(5, 10), (5, 7)]) == knapsack(10, [[5, 10], [5, 7]])


# ---------- Randomized comparison against brute force (fixed seeds) ----------

@pytest.mark.parametrize("seed", range(60))
def test_matches_brute_force_on_random_instances(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 8)
    items = [(rng.randint(1, 15), rng.randint(0, 20)) for _ in range(n)]
    capacity = rng.randint(1, 40)
    assert knapsack(capacity, items) == brute_force(capacity, items)


# ---------- Randomized comparison against independent DP (fixed seeds) ----------

@pytest.mark.parametrize("seed", range(60))
def test_matches_reference_dp_on_larger_random_instances(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(0, 30)
    items = [(rng.randint(1, 25), rng.randint(0, 50)) for _ in range(n)]
    capacity = rng.randint(0, 80)
    assert knapsack(capacity, items) == reference_dp(capacity, items)


# ---------- Larger instances (still fast) ----------

def test_larger_unit_weight_instance():
    items = [(1, 1)] * 100
    assert knapsack(60, items) == 60
    assert knapsack(150, items) == 100


def test_large_capacity_small_item_set():
    items = [(1000, 1), (2000, 3), (3000, 7)]
    assert knapsack(10**5, items) == 11
    # Total weight is 6000. Best subset under 5000 is {2000, 3000}: value 10.
    assert knapsack(5000, items) == 10


@pytest.mark.parametrize("capacity, expected", [
    (999, 0),    # nothing fits
    (1000, 1),   # only the 1000-weight item
    (2999, 3),   # 2000 alone; 1000+2000 = 3000 is too heavy
    (3000, 7),   # 3000 alone beats 1000+2000 (value 4)
    (4000, 8),   # 1000+3000
    (5000, 10),  # 2000+3000
    (6000, 11),  # everything
])
def test_large_capacity_boundaries_for_three_items(capacity, expected):
    items = [(1000, 1), (2000, 3), (3000, 7)]
    assert knapsack(capacity, items) == expected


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


def test_single_element_item_raises_value_error():
    with pytest.raises(ValueError):
        knapsack(5, [(1,)])
