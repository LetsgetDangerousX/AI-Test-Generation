import itertools
import random

import pytest

from knapsack import knapsack


def brute_force(capacity, items):
    best = 0
    for size in range(len(items) + 1):
        for combo in itertools.combinations(items, size):
            if sum(w for w, _ in combo) <= capacity:
                best = max(best, sum(v for _, v in combo))
    return best


def test_spec_example():
    items = [(60, 10), (50, 8), (20, 4), (20, 4), (8, 3), (3, 2)]
    assert knapsack(100, items) == 19


@pytest.mark.parametrize("capacity", [0, 1, 10, 1000])
def test_no_items_gives_zero(capacity):
    assert knapsack(capacity, []) == 0


@pytest.mark.parametrize(
    "items",
    [
        [(1, 5)],
        [(3, 10), (2, 7)],
        [(100, 100)],
    ],
)
def test_zero_capacity_with_positive_weights_gives_zero(items):
    assert knapsack(0, items) == 0


@pytest.mark.parametrize(
    "capacity, expected",
    [
        (1, 0),
        (4, 0),
        (5, 9),
        (6, 9),
        (50, 9),
    ],
)
def test_single_item_boundary(capacity, expected):
    assert knapsack(capacity, [(5, 9)]) == expected


def test_capacity_one_picks_best_unit_item():
    assert knapsack(1, [(1, 3), (1, 8), (1, 5)]) == 8


def test_all_items_too_heavy():
    assert knapsack(5, [(6, 10), (7, 20), (100, 30)]) == 0


def test_all_items_fit_exactly():
    assert knapsack(6, [(1, 2), (2, 3), (3, 4)]) == 9


def test_all_items_fit_with_room_to_spare():
    assert knapsack(100, [(1, 2), (2, 3), (3, 4)]) == 9


def test_one_short_of_fitting_everything():
    assert knapsack(5, [(1, 2), (2, 3), (3, 4)]) == 7


def test_item_is_not_reused():
    assert knapsack(10, [(2, 7)]) == 7


def test_unbounded_choice_is_not_allowed():
    assert knapsack(10, [(1, 5), (10, 12)]) == 12


def test_identical_items_are_each_usable_once():
    assert knapsack(10, [(5, 10), (5, 10), (5, 10)]) == 20


def test_greedy_by_value_fails():
    assert knapsack(10, [(6, 7), (5, 5), (5, 5)]) == 10


def test_greedy_by_ratio_fails():
    assert knapsack(50, [(10, 60), (20, 100), (30, 120)]) == 220


def test_classic_four_items():
    assert knapsack(10, [(5, 10), (4, 40), (6, 30), (3, 50)]) == 90


@pytest.mark.parametrize(
    "capacity, expected",
    [
        (1, 1),
        (2, 6),
        (3, 7),
        (4, 7),
        (5, 18),
        (6, 22),
        (7, 28),
        (8, 29),
        (9, 34),
        (10, 35),
        (11, 40),
        (12, 46),
        (13, 50),
        (21, 75),
        (100, 75),
    ],
)
def test_various_capacities(capacity, expected):
    items = [(1, 1), (2, 6), (5, 18), (6, 22), (7, 28)]
    assert knapsack(capacity, items) == expected


def test_best_item_first():
    assert knapsack(3, [(3, 100), (1, 1), (2, 2)]) == 100


def test_best_item_last():
    assert knapsack(3, [(1, 1), (2, 2), (3, 100)]) == 100


@pytest.mark.parametrize(
    "items",
    list(itertools.permutations([(2, 3), (3, 4), (4, 5), (5, 6)])),
)
def test_item_order_does_not_matter(items):
    assert knapsack(5, list(items)) == 7


def test_zero_value_items_add_nothing():
    assert knapsack(5, [(1, 0), (2, 0), (3, 0)]) == 0


def test_negative_value_items_are_left_out():
    assert knapsack(5, [(1, -10), (2, 4), (1, -1)]) == 4


def test_single_zero_weight_item_with_positive_capacity():
    assert knapsack(3, [(0, 5)]) == 5


def test_float_values():
    assert knapsack(3, [(1, 1.5), (2, 2.25), (3, 3.5)]) == 3.75


def test_large_values():
    assert knapsack(2, [(1, 10**18), (1, 10**18 + 1)]) == 2 * 10**18 + 1


def test_list_pairs_are_accepted():
    assert knapsack(5, [[2, 3], [3, 4]]) == 7


def test_tuple_of_items_is_accepted():
    assert knapsack(5, ((2, 3), (3, 4))) == 7


def test_input_is_not_mutated():
    items = [(3, 4), (1, 2), (2, 3)]
    knapsack(4, items)
    assert items == [(3, 4), (1, 2), (2, 3)]


def test_repeated_calls_are_independent():
    assert knapsack(10, [(5, 100)]) == 100
    assert knapsack(10, [(5, 1)]) == 1
    assert knapsack(4, [(5, 100)]) == 0


def test_many_unit_items():
    items = [(1, value) for value in range(1, 51)]
    assert knapsack(10, items) == sum(range(41, 51))


@pytest.mark.parametrize("seed", range(40))
def test_matches_brute_force(seed):
    rng = random.Random(seed)
    items = [
        (rng.randint(1, 15), rng.randint(0, 30))
        for _ in range(rng.randint(1, 9))
    ]
    capacity = rng.randint(0, 40)
    assert knapsack(capacity, items) == brute_force(capacity, items)


@pytest.mark.parametrize("bad_item", [(1,), (1, 2, 3)])
def test_malformed_item_raises_value_error(bad_item):
    with pytest.raises(ValueError):
        knapsack(5, [bad_item])


def test_non_iterable_item_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(5, [7])


def test_none_items_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(5, None)


def test_non_integer_capacity_raises_type_error():
    with pytest.raises(TypeError):
        knapsack(5.5, [(1, 2)])
