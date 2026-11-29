import random

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    """Exhaustively check every subset. Only for small inputs."""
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


def reference_dp(capacity, items):
    """Independent 1-D 0/1 knapsack DP. Requires capacity >= 0 and weights >= 1."""
    dp = [0] * (capacity + 1)
    for w, v in items:
        for c in range(capacity, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[capacity]


def make_items(rng, n, max_weight, max_value):
    return [(rng.randint(1, max_weight), rng.randint(0, max_value)) for _ in range(n)]


SPEC_ITEMS = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]


# --- Specification example -------------------------------------------------

def test_spec_example_returns_19():
    assert knapsack(100, SPEC_ITEMS) == 19


# --- Known small cases -----------------------------------------------------

@pytest.mark.parametrize(
    "capacity, items, expected",
    [
        # Empty and trivial inputs
        (10, [], 0),
        (0, [], 0),
        (0, [(1, 5)], 0),
        # Single item boundaries
        (10, [(4, 7)], 7),
        (4, [(4, 7)], 7),          # exact fit must be accepted
        (3, [(4, 7)], 0),          # one unit short must be rejected
        (5, [(5, 10)], 10),
        # Each item may be used at most once (0/1, not unbounded)
        (15, [(5, 10)], 10),
        (10, [(5, 10)], 10),
        (9, [(5, 10)], 10),        # item fits, so its value is taken
        (4, [(5, 10)], 0),         # item does not fit
        # Two items that both fit
        (5, [(2, 3), (3, 4)], 7),
        # Two items that conflict; pick the better one
        (3, [(3, 10), (2, 7)], 10),
        (2, [(3, 10), (2, 7)], 7),
        # Classic textbook cases
        (7, [(1, 1), (3, 4), (4, 5), (5, 7)], 9),
        (50, [(10, 60), (20, 100), (30, 120)], 220),
        # Duplicate identical items are distinct items
        (8, [(4, 5), (4, 5), (4, 5)], 10),
        (12, [(4, 5), (4, 5), (4, 5)], 15),
        # Best item is last, so the final row must be consulted
        (10, [(1, 1), (1, 1), (10, 100)], 100),
        (9, [(1, 1), (1, 1), (10, 100)], 2),
        # Best item is first
        (10, [(10, 100), (1, 1), (1, 1)], 100),
        # Heavy item that fits vs. two light items that together are better
        (5, [(5, 10), (3, 4), (2, 3)], 10),
        (5, [(5, 9), (3, 4), (2, 3)], 9),
        # Items that cannot fit at all
        (4, [(5, 5), (6, 6)], 0),
        # Zero-value items never help
        (5, [(1, 0), (2, 0)], 0),
        (5, [(1, 0), (2, 3)], 3),
        # Negative-value items are never taken
        (10, [(1, -5), (2, -1)], 0),
        (10, [(1, -5), (2, 4)], 4),
        # Large values must not overflow or lose precision
        (2, [(1, 10**12), (1, 10**12)], 2 * 10**12),
    ],
)
def test_known_cases(capacity, items, expected):
    assert knapsack(capacity, items) == expected


# --- Zero-capacity and single-unit boundaries ------------------------------

@pytest.mark.parametrize("items", [[(1, 1)], [(1, 100), (2, 50)], [(5, 5)]])
def test_zero_capacity_with_positive_weight_items_returns_zero(items):
    assert knapsack(0, items) == 0


def test_capacity_one_takes_unit_weight_item():
    assert knapsack(1, [(1, 9)]) == 9


def test_capacity_one_with_only_heavier_items_returns_zero():
    assert knapsack(1, [(2, 9), (3, 8)]) == 0


# --- Zero-weight items (positive capacity only) ----------------------------

def test_single_zero_weight_item_taken_at_positive_capacity():
    assert knapsack(5, [(0, 7)]) == 7


def test_multiple_zero_weight_items_all_taken_at_positive_capacity():
    assert knapsack(5, [(0, 3), (0, 4), (0, 5)]) == 12


# --- Capacity boundary values ----------------------------------------------

def test_capacity_equal_to_total_weight_takes_everything():
    items = [(2, 3), (4, 5), (6, 7)]
    assert knapsack(12, items) == 15


def test_capacity_above_total_weight_takes_everything():
    items = [(2, 3), (4, 5), (6, 7)]
    assert knapsack(1000, items) == 15


def test_capacity_one_below_total_weight_drops_lowest_value_subset():
    # Weight 12 total exceeds 11. Best feasible subset is {4, 6} with value 12.
    items = [(2, 3), (4, 5), (6, 7)]
    assert knapsack(11, items) == 12


@pytest.mark.parametrize("capacity", [-1, -10])
def test_negative_capacity_returns_zero(capacity):
    assert knapsack(capacity, SPEC_ITEMS) == 0


# --- Return type -----------------------------------------------------------

def test_result_is_int():
    result = knapsack(100, SPEC_ITEMS)
    assert isinstance(result, int)
    assert not isinstance(result, bool)


# --- Input container flexibility -------------------------------------------

def test_items_given_as_lists_are_accepted():
    items = [list(pair) for pair in SPEC_ITEMS]
    assert knapsack(100, items) == 19


def test_input_items_not_mutated():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    snapshot = list(items)
    knapsack(100, items)
    assert items == snapshot


# --- Brute-force cross-check on small random inputs ------------------------

@pytest.mark.parametrize("seed", range(25))
def test_matches_brute_force_on_small_random_inputs(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 8)
    items = make_items(rng, n, max_weight=15, max_value=50)
    capacity = rng.randint(0, 40)
    assert knapsack(capacity, items) == brute_force(capacity, items)


# --- Reference-DP cross-check on medium random inputs ----------------------

@pytest.mark.parametrize("seed", range(10))
def test_matches_reference_dp_on_medium_random_inputs(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(30, 50)
    items = make_items(rng, n, max_weight=50, max_value=100)
    capacity = rng.randint(0, 400)
    assert knapsack(capacity, items) == reference_dp(capacity, items)


# --- Structural properties -------------------------------------------------

def test_result_is_nondecreasing_in_capacity():
    items = [(3, 4), (4, 5), (7, 11), (2, 2), (5, 8)]
    results = [knapsack(c, items) for c in range(0, 25)]
    assert all(a <= b for a, b in zip(results, results[1:]))


def test_result_never_exceeds_total_value():
    items = [(3, 4), (4, 5), (7, 11), (2, 2), (5, 8)]
    total_value = sum(v for _, v in items)
    for c in range(0, 25):
        assert knapsack(c, items) <= total_value


@pytest.mark.parametrize("seed", range(5))
def test_result_invariant_under_item_order(seed):
    rng = random.Random(seed)
    items = make_items(rng, 12, max_weight=20, max_value=30)
    capacity = rng.randint(0, 60)
    expected = knapsack(capacity, items)

    shuffled = list(items)
    rng.shuffle(shuffled)
    assert knapsack(capacity, shuffled) == expected
    assert knapsack(capacity, list(reversed(items))) == expected


@pytest.mark.parametrize("factor", [2, 3, 7])
def test_scaling_all_values_scales_result(factor):
    items = [(3, 4), (4, 5), (7, 11), (2, 2), (5, 8)]
    scaled = [(w, v * factor) for w, v in items]
    for capacity in range(0, 20):
        assert knapsack(capacity, scaled) == factor * knapsack(capacity, items)


def test_adding_item_heavier_than_capacity_changes_nothing():
    items = [(3, 4), (4, 5), (7, 11)]
    base = knapsack(10, items)
    assert knapsack(10, items + [(11, 1000)]) == base


def test_adding_zero_value_item_changes_nothing():
    items = [(3, 4), (4, 5), (7, 11)]
    base = knapsack(10, items)
    assert knapsack(10, items + [(1, 0)]) == base


def test_adding_item_never_decreases_result():
    items = [(3, 4), (4, 5), (7, 11)]
    base = knapsack(10, items)
    assert knapsack(10, items + [(2, 1)]) >= base


# --- Error conditions ------------------------------------------------------

def test_none_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10, None)


def test_float_capacity_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10.5, [(1, 1)])
