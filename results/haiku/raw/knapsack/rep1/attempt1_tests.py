import itertools
import random

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    """Reference oracle: try every subset of items."""
    best = 0
    n = len(items)
    for r in range(n + 1):
        for combo in itertools.combinations(items, r):
            weight = sum(w for w, _ in combo)
            value = sum(v for _, v in combo)
            if weight <= capacity and value > best:
                best = value
    return best


def reference_dp(capacity, items):
    """Independent 1-D 0/1 knapsack DP used for larger instances."""
    if capacity < 0:
        return 0
    best = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            candidate = best[c - weight] + value
            if candidate > best[c]:
                best[c] = candidate
    return best[capacity]


# ---------- Spec example and classic cases ----------

def test_spec_example():
    assert knapsack(100, [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]) == 19


def test_classic_small_instance():
    items = [(1, 1), (3, 4), (4, 5), (5, 7)]
    assert knapsack(7, items) == 9


def test_greedy_by_value_trap():
    items = [(10, 60), (20, 100), (30, 120)]
    assert knapsack(50, items) == 220


def test_greedy_by_ratio_trap():
    items = [(1, 2), (2, 3), (3, 4)]
    assert knapsack(4, items) == 6


def test_duplicate_items_are_zero_one():
    # Each copy can be taken at most once; only two fit in capacity 4.
    assert knapsack(4, [(2, 3), (2, 3), (2, 3)]) == 6


# ---------- Empty and trivial inputs ----------

def test_empty_items_returns_zero():
    assert knapsack(10, []) == 0


def test_empty_items_zero_capacity_returns_zero():
    assert knapsack(0, []) == 0


def test_zero_capacity_positive_weights_returns_zero():
    assert knapsack(0, [(1, 100), (2, 50)]) == 0


def test_negative_capacity_returns_zero():
    assert knapsack(-1, [(1, 5), (2, 6)]) == 0


def test_single_item_fits():
    assert knapsack(5, [(5, 10)]) == 10


def test_single_item_does_not_fit():
    assert knapsack(4, [(5, 10)]) == 0


# ---------- Boundary values ----------

def test_exact_fit_is_allowed():
    assert knapsack(3, [(3, 4)]) == 4


def test_one_below_exact_fit_is_rejected():
    assert knapsack(2, [(3, 4)]) == 0


def test_all_items_fit_returns_sum_of_values():
    items = [(1, 4), (2, 5), (3, 6)]
    assert knapsack(6, items) == 15


def test_total_weight_exactly_capacity():
    items = [(2, 3), (3, 4), (5, 9)]
    assert knapsack(5, items) == 9  # best is (2,3)+(3,4)=7, or (5,9); 9 wins


def test_nothing_fits_returns_zero():
    items = [(10, 100), (11, 200)]
    assert knapsack(9, items) == 0


def test_zero_value_items_contribute_nothing():
    assert knapsack(10, [(5, 0), (3, 0)]) == 0


def test_zero_value_item_does_not_block_valuable_item():
    assert knapsack(5, [(5, 0), (5, 7)]) == 7


def test_zero_weight_item_is_always_taken():
    assert knapsack(3, [(0, 5)]) == 5


def test_zero_weight_item_added_to_optimal_set():
    assert knapsack(4, [(3, 10), (0, 2)]) == 12


def test_large_capacity_small_items_takes_everything():
    items = [(1, 1), (2, 2), (3, 3)]
    assert knapsack(1000, items) == 6


# ---------- Return type ----------

def test_returns_int():
    result = knapsack(10, [(3, 4), (4, 5)])
    assert isinstance(result, int)
    assert result == 9  # both items fit (total weight 7 <= 10)


# ---------- Input handling ----------

def test_does_not_mutate_items():
    items = [(60, 10), (50, 8), (20, 4), (8, 3), (3, 2)]
    snapshot = list(items)
    knapsack(100, items)
    assert items == snapshot


def test_accepts_list_pairs():
    assert knapsack(5, [[2, 3], [3, 4]]) == 7


def test_float_capacity_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10.5, [(1, 1)])


# ---------- Exact expected values on fixed inputs ----------

@pytest.mark.parametrize(
    "capacity, items, expected",
    [
        (0, [(1, 1)], 0),
        (1, [(1, 1)], 1),
        (10, [(5, 10), (5, 10), (5, 10)], 20),
        (4, [(2, 6), (2, 10), (3, 12)], 16),   # 2+2 fits (weight 4); 2+3 does not
        (7, [(2, 6), (2, 10), (3, 12)], 28),   # all three fit exactly (weight 7)
        (9, [(2, 6), (2, 10), (3, 12)], 28),
        (50, [(10, 60), (20, 100), (30, 120)], 220),
    ],
)
def test_parametrized_exact_values(capacity, items, expected):
    assert knapsack(capacity, items) == expected


# ---------- Oracle comparison on small random instances ----------

@pytest.mark.parametrize("seed", range(40))
def test_matches_brute_force_on_random_small_instances(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 9)
    items = [(rng.randint(1, 15), rng.randint(0, 30)) for _ in range(n)]
    capacity = rng.randint(0, 40)
    expected = brute_force(capacity, items)
    assert knapsack(capacity, items) == expected, (
        f"seed={seed} capacity={capacity} items={items}"
    )


# ---------- Property-based checks with fixed seed ----------

@pytest.mark.parametrize("seed", range(10))
def test_order_of_items_does_not_matter(seed):
    rng = random.Random(100 + seed)
    items = [(rng.randint(1, 12), rng.randint(1, 20)) for _ in range(7)]
    capacity = rng.randint(5, 30)
    baseline = knapsack(capacity, items)
    shuffled = list(items)
    rng.shuffle(shuffled)
    assert knapsack(capacity, shuffled) == baseline


def test_monotonic_in_capacity():
    items = [(4, 9), (3, 5), (7, 12), (2, 2), (5, 8)]
    results = [knapsack(c, items) for c in range(0, 25)]
    assert results == sorted(results)


def test_adding_item_never_decreases_value():
    rng = random.Random(2024)
    base = [(rng.randint(1, 10), rng.randint(1, 15)) for _ in range(5)]
    capacity = 20
    before = knapsack(capacity, base)
    extended = base + [(rng.randint(1, 10), rng.randint(1, 15))]
    assert knapsack(capacity, extended) >= before


def test_scaling_values_scales_result():
    items = [(3, 4), (4, 5), (2, 3), (6, 9)]
    capacity = 9
    base = knapsack(capacity, items)
    scaled = [(w, v * 7) for w, v in items]
    assert knapsack(capacity, scaled) == base * 7


def test_increasing_capacity_by_total_weight_takes_all():
    items = [(2, 3), (5, 7), (1, 1)]
    total_weight = sum(w for w, _ in items)
    total_value = sum(v for _, v in items)
    assert knapsack(total_weight, items) == total_value
    assert knapsack(total_weight - 1, items) < total_value


# ---------- Larger instances against independent reference ----------

def test_larger_instance_matches_reference_dp():
    rng = random.Random(7)
    items = [(rng.randint(1, 60), rng.randint(1, 100)) for _ in range(60)]
    capacity = 500
    assert knapsack(capacity, items) == reference_dp(capacity, items)


@pytest.mark.parametrize("seed", range(5))
def test_medium_instances_match_reference_dp(seed):
    rng = random.Random(900 + seed)
    items = [(rng.randint(1, 40), rng.randint(0, 80)) for _ in range(30)]
    capacity = rng.randint(50, 300)
    assert knapsack(capacity, items) == reference_dp(capacity, items)
