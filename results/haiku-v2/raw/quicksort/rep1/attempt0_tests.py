import itertools
import random
from collections import Counter

import pytest

from quicksort import quicksort


# --- Known-answer cases -----------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([0], [0]),
        ([5], [5]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([3, 1, 2], [1, 2, 3]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 2], [2, 2]),
        ([1, 1, 1, 1], [1, 1, 1, 1]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([5, 3, 5, 1, 5], [1, 3, 5, 5, 5]),
        ([-1, -2, -3], [-3, -2, -1]),
        ([-1, 0, 1], [-1, 0, 1]),
        ([0, 0, 0], [0, 0, 0]),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], list(range(1, 11))),
        ([1, 10, 2, 20, 3, 30], [1, 2, 3, 10, 20, 30]),
        ([100, -100, 0], [-100, 0, 100]),
        ([2**63, -(2**63), 0], [-(2**63), 0, 2**63]),
        ([10**30, -(10**30), 1], [-(10**30), 1, 10**30]),
        ([True, False, True], [False, True, True]),
    ],
)
def test_sorts_known_cases(arr, expected):
    assert quicksort(arr) == expected


# --- Pivot and partition boundary behaviour ---------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 1, 3], [1, 2, 3]),        # pivot is middle value
        ([1, 3, 2], [1, 2, 3]),        # pivot is smallest
        ([3, 1, 2, 3], [1, 2, 3, 3]),  # pivot duplicated in tail
        ([3, 3, 1], [1, 3, 3]),        # duplicate of pivot in greater side
        ([1, 3, 3], [1, 3, 3]),
        ([2, 2, 1], [1, 2, 2]),        # duplicates equal to pivot
        ([5, 5, 5, 1], [1, 5, 5, 5]),
        ([1, 5, 5, 5], [1, 5, 5, 5]),
    ],
)
def test_pivot_and_duplicate_boundaries(arr, expected):
    assert quicksort(arr) == expected


def test_all_equal_elements_are_not_dropped():
    arr = [7] * 50
    result = quicksort(arr)
    assert result == [7] * 50
    assert len(result) == 50


def test_two_element_both_orders():
    assert quicksort([9, 4]) == [4, 9]
    assert quicksort([4, 9]) == [4, 9]


# --- Structural properties --------------------------------------------------

def test_empty_input_returns_empty_list_type():
    result = quicksort([])
    assert result == []
    assert isinstance(result, list)


def test_returns_list_for_tuple_input():
    result = quicksort((3, 1, 2))
    assert result == [1, 2, 3]
    assert isinstance(result, list)


def test_does_not_mutate_input():
    arr = [4, 2, 5, 1, 3]
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot


def test_returns_new_list_object_for_nonempty_input():
    arr = [2, 1]
    result = quicksort(arr)
    assert result is not arr
    assert result == [1, 2]


def test_returns_new_list_object_for_empty_input():
    arr = []
    result = quicksort(arr)
    assert result is not arr


def test_already_sorted_input_is_unchanged_in_value():
    arr = [1, 2, 3, 4, 5]
    assert quicksort(arr) == arr


def test_idempotent():
    arr = [9, -3, 4, 4, 0, 7, -3]
    once = quicksort(arr)
    assert quicksort(once) == once


def test_length_preserved():
    arr = [5, 1, 4, 1, 5, 9, 2, 6]
    assert len(quicksort(arr)) == len(arr)


def test_multiset_preserved():
    arr = [5, 1, 4, 1, 5, 9, 2, 6, -1, 0]
    assert Counter(quicksort(arr)) == Counter(arr)


def test_min_and_max_at_ends():
    arr = [4, 8, -2, 15, 0, 3]
    result = quicksort(arr)
    assert result[0] == min(arr) == -2
    assert result[-1] == max(arr) == 15


# --- Exhaustive small inputs (catch off-by-one / partition bugs) ------------

@pytest.mark.parametrize("n", range(0, 7))
def test_all_permutations_of_distinct_values(n):
    base = list(range(n))
    for perm in itertools.permutations(base):
        assert quicksort(list(perm)) == base, f"failed on {perm}"


@pytest.mark.parametrize("n", range(0, 5))
def test_all_inputs_with_duplicates(n):
    values = [0, 1, 2]
    for combo in itertools.product(values, repeat=n):
        arr = list(combo)
        assert quicksort(arr) == sorted(arr), f"failed on {arr}"


# --- Seeded randomized comparison against the oracle ------------------------

@pytest.mark.parametrize("seed", [1, 2, 3, 42, 1234])
@pytest.mark.parametrize("size", [0, 1, 2, 10, 50, 150])
def test_matches_sorted_on_seeded_random_lists(seed, size):
    rng = random.Random(seed)
    arr = [rng.randint(-1000, 1000) for _ in range(size)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [7, 8, 9])
def test_matches_sorted_with_heavy_duplicates(seed):
    rng = random.Random(seed)
    arr = [rng.randint(0, 3) for _ in range(200)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [11, 12])
def test_matches_sorted_on_larger_seeded_list(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-10**6, 10**6) for _ in range(400)]
    assert quicksort(arr) == sorted(arr)


# --- Ordered and reversed inputs (worst-case pivot patterns) ----------------

@pytest.mark.parametrize("size", [10, 100, 300])
def test_ascending_input(size):
    arr = list(range(size))
    assert quicksort(arr) == arr


@pytest.mark.parametrize("size", [10, 100, 300])
def test_descending_input(size):
    arr = list(range(size, 0, -1))
    assert quicksort(arr) == list(range(1, size + 1))


@pytest.mark.parametrize("size", [10, 100])
def test_organ_pipe_input(size):
    half = list(range(size))
    arr = half + half[::-1]
    assert quicksort(arr) == sorted(arr)


# --- Error conditions -------------------------------------------------------

def test_non_iterable_int_raises_type_error():
    with pytest.raises(TypeError):
        quicksort(5)


def test_mixed_types_raise_type_error_pivot_first():
    with pytest.raises(TypeError):
        quicksort([1, "a"])


def test_mixed_types_raise_type_error_pivot_str():
    with pytest.raises(TypeError):
        quicksort(["a", 1])


def test_mixed_types_deep_in_list_raise_type_error():
    with pytest.raises(TypeError):
        quicksort([3, 1, 2, "x", 5])
