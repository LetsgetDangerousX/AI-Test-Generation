import itertools
import random

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    """Reference answer by trying every subset. Only valid for positive weights."""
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
    """Independent 1-D 0/1 knapsack oracle. Valid for non-negative weights."""
    if capacity < 0:
        return 0
    best = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            candidate = best[c - weight] + value
            if candidate > best[c]:
                best[c] = candidate
    return best[capacity]


# ---------- Spec example and classic instances ----------

def test_spec_example():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    assert knapsack(100, items) == 19


def test_classic_greedy_failure_case():
    # Ratio-greedy would pick 60+100 = 160; optimal is 100+120 = 220.
    items = [(10, 60), (20, 100), (30, 120)]
    assert knapsack(50, items) == 220


def test_greedy_by_value_failure_case():
    # Greedy by highest value picks (5,10) and then nothing else fits (8 - 5 = 3).
    # Optimal is the two weight-4 items, value 14.
    items = [(5, 10), (4, 7), (4, 7)]
    assert knapsack(8, items) == 14


@pytest.mark.parametrize(
    "capacity, expected",
    [
        (7, 9),    # items (3,4) + (4,5) weight 7 value 9
        (4, 5),    # item (4,5) alone; (1,1)+(3,4) gives only 5 as well
        (5, 7),    # item (5,7) alone
        (6, 8),    # items (1,1) + (5,7) weight 6 value 8
        (12, 16),  # items (3,4) + (4,5) + (5,7) weight 12 value 16
    ],
)
def test_small_classic_instance(capacity, expected):
    items = [(1, 1), (3, 4), (4, 5), (5, 7)]
    # Cross-check the stated expectation against an exhaustive search.
    assert brute_force(capacity, items) == expected
    assert knapsack(capacity, items) == expected


# ---------- Normal cases ----------

def test_exact_fit_takes_everything():
    items = [(2, 3), (3, 4), (5, 6)]
    assert knapsack(10, items) == 13


def test_large_capacity_takes_all_items():
    items = [(2, 3), (3, 4), (5, 6), (7, 1)]
    assert knapsack(1000, items) == 14


def test_capacity_equal_to_total_weight_takes_all():
    assert knapsack(6, [(1, 1), (2, 2), (3, 3)]) == 6


def test_single_item_fits_exactly():
    assert knapsack(10, [(10, 5)]) == 5


def test_single_item_fits_with_room_to_spare():
    assert knapsack(15, [(10, 5)]) == 5


def test_choose_higher_value_over_higher_weight_when_only_one_fits():
    assert knapsack(10, [(10, 1), (9, 100)]) == 100


def test_two_items_best_pair_beats_single_heavy_item():
    # Pair (4,6)+(5,9) has weight 9 and value 15, beating the heavy item alone.
    items = [(10, 16), (4, 6), (5, 9)]
    assert knapsack(9, items) == 15


def test_overweight_items_are_ignored_while_others_are_used():
    # (9, 50) can never fit in capacity 8; the best choice is (4,6)+(3,5).
    items = [(9, 50), (4, 6), (3, 5)]
    assert knapsack(8, items) == 11


@pytest.mark.parametrize(
    "capacity, items, expected",
    [
        (10, [(5, 10), (5, 10), (5, 10)], 20),
        (1, [(1, 1)], 1),
        (2, [(1, 1), (1, 1)], 2),
        (3, [(2, 3), (2, 3)], 3),
        (5, [(5, 1)], 1),          # weight equal to capacity: boundary is inclusive
        (4, [(5, 1)], 0),          # weight one above capacity: excluded
        (5, [(2, 3), (3, 4)], 7),  # exact sum of weights
        (4, [(2, 3), (3, 4)], 4),  # only one of the two fits
    ],
)
def test_boundary_and_small_hand_computed_cases(capacity, items, expected):
    assert knapsack(capacity, items) == expected


def test_huge_value_is_handled_exactly():
    assert knapsack(1000, [(1, 10**12)]) == 10**12


def test_items_given_as_tuple_of_tuples():
    assert knapsack(5, ((2, 3), (3, 4))) == 7


# ---------- 0/1 semantics: each item at most once ----------

def test_item_cannot_be_taken_twice():
    # Unbounded knapsack would give 12 (three copies, weight 9).
    assert knapsack(10, [(3, 4)]) == 4


def test_duplicate_items_are_separate_choices():
    # Four identical items weight 5 value 3; capacity 10 fits exactly two.
    assert knapsack(10, [(5, 3)] * 4) == 6


def test_item_used_once_even_with_spare_capacity():
    assert knapsack(100, [(1, 10)]) == 10


# ---------- Edge cases ----------

def test_empty_items_returns_zero():
    assert knapsack(10, []) == 0


def test_empty_items_zero_capacity_returns_zero():
    assert knapsack(0, []) == 0


def test_zero_capacity_returns_zero():
    assert knapsack(0, [(1, 1), (2, 2)]) == 0


def test_negative_capacity_returns_zero():
    assert knapsack(-1, [(1, 5)]) == 0


def test_all_items_too_heavy_returns_zero():
    assert knapsack(10, [(11, 100), (20, 50)]) == 0


def test_capacity_one_below_only_item_weight_returns_zero():
    assert knapsack(4, [(5, 100)]) == 0


def test_zero_value_items_contribute_nothing():
    assert knapsack(5, [(2, 0), (3, 0)]) == 0


def test_zero_value_item_does_not_block_valuable_item():
    assert knapsack(5, [(2, 0), (5, 9)]) == 9


def test_zero_weight_item_with_positive_capacity_is_free():
    # Positive capacity: zero-weight item is always takeable.
    assert knapsack(3, [(0, 5)]) == 5


def test_zero_weight_item_with_positive_capacity_and_other_item():
    # Zero-weight item alongside a positive-weight item that does not fill
    # the knapsack: both can be taken.
    assert knapsack(5, [(0, 2), (3, 5)]) == 7


# ---------- Properties ----------

@pytest.mark.parametrize(
    "items",
    [list(p) for p in itertools.permutations([(1, 1), (3, 4), (4, 5), (5, 7)])],
)
def test_result_independent_of_item_order(items):
    assert knapsack(7, items) == 9


def test_result_nondecreasing_in_capacity():
    items = [(2, 3), (3, 4), (4, 5), (5, 6)]
    results = [knapsack(cap, items) for cap in range(0, 16)]
    assert all(a <= b for a, b in zip(results, results[1:]))


def test_adding_item_never_decreases_result():
    base = [(2, 3), (3, 4)]
    extended = base + [(1, 2)]
    for cap in range(0, 10):
        assert knapsack(cap, extended) >= knapsack(cap, base)


def test_repeated_calls_give_same_result():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    first = knapsack(100, items)
    second = knapsack(100, items)
    assert first == second == 19


def test_input_list_not_mutated():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    snapshot = list(items)
    knapsack(100, items)
    assert items == snapshot


# ---------- Cross-check against brute force (fixed seed) ----------

def test_matches_brute_force_on_seeded_random_instances():
    rng = random.Random(2024)
    for _ in range(200):
        n = rng.randint(0, 8)
        items = [(rng.randint(1, 20), rng.randint(0, 30)) for _ in range(n)]
        capacity = rng.randint(0, 60)
        assert knapsack(capacity, items) == brute_force(capacity, items), (
            f"capacity={capacity}, items={items}"
        )


# ---------- Cross-check against independent DP on larger seeded instances ----------

def test_matches_reference_dp_on_larger_seeded_instances():
    rng = random.Random(7)
    for _ in range(25):
        n = rng.randint(10, 30)
        items = [(rng.randint(1, 50), rng.randint(0, 100)) for _ in range(n)]
        capacity = rng.randint(0, 400)
        assert knapsack(capacity, items) == reference_dp(capacity, items), (
            f"capacity={capacity}, items={items}"
        )


# ---------- Error conditions ----------

def test_none_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10, None)


def test_float_capacity_with_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(10.0, [(1, 1)])


def test_string_capacity_with_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack("10", [(1, 1)])


def test_non_pair_item_raises_type_error():
    # Unpacking a bare integer as (weight, value) fails.
    with pytest.raises(TypeError):
        knapsack(10, [1, 2])


def test_triple_item_raises_value_error():
    # Unpacking a 3-tuple into two names fails.
    with pytest.raises(ValueError):
        knapsack(10, [(1, 2, 3)])
