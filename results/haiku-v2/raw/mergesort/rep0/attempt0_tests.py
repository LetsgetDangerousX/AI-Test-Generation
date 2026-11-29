import itertools
import random
import sys
from collections import Counter

import pytest

from mergesort import mergesort


# --- Trivial and boundary sizes ---

def test_empty_list_returns_empty_list():
    assert mergesort([]) == []


def test_single_positive_element():
    assert mergesort([7]) == [7]


def test_single_negative_element():
    assert mergesort([-3]) == [-3]


def test_single_zero_element():
    assert mergesort([0]) == [0]


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([5, 5], [5, 5]),
        ([0, -1], [-1, 0]),
        ([-1, 0], [-1, 0]),
    ],
)
def test_two_elements(arr, expected):
    assert mergesort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([3, 1, 2], [1, 2, 3]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 1, 3], [1, 2, 3]),
    ],
)
def test_three_elements_all_orders(arr, expected):
    assert mergesort(arr) == expected


# --- Normal and edge-case values ---

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([4, 1, 3, 9, 7], [1, 3, 4, 7, 9]),
        ([4, 1, 3, 9, 7, 2], [1, 2, 3, 4, 7, 9]),
        ([1, 1, 1, 1], [1, 1, 1, 1]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([-5, 10, -5, 0], [-5, -5, 0, 10]),
        (list(range(10)), list(range(10))),
        (list(range(10, 0, -1)), list(range(1, 11))),
        ([-4, -1, -3, -2], [-4, -3, -2, -1]),
        ([10**12, -10**12, 0], [-10**12, 0, 10**12]),
        ([sys.maxsize, -sys.maxsize - 1, 0], [-sys.maxsize - 1, 0, sys.maxsize]),
        ([1, -1] * 5, [-1] * 5 + [1] * 5),
        ([0, 0, 0, 1, 0], [0, 0, 0, 0, 1]),
    ],
)
def test_normal_and_edge_values(arr, expected):
    assert mergesort(arr) == expected


def test_already_sorted_large_input():
    arr = list(range(1000))
    assert mergesort(arr) == list(range(1000))


def test_reverse_sorted_large_input():
    arr = list(range(1000, 0, -1))
    assert mergesort(arr) == list(range(1, 1001))


def test_all_equal_large_input():
    arr = [42] * 500
    assert mergesort(arr) == [42] * 500


# --- Exhaustive checks over all orderings ---

@pytest.mark.parametrize("n", range(0, 6))
def test_all_permutations_of_distinct_values_sort_correctly(n):
    expected = list(range(n))
    for perm in itertools.permutations(expected):
        assert mergesort(list(perm)) == expected


def test_all_distinct_orderings_of_multiset_with_duplicates():
    base = [2, 0, 2, 1]
    expected = [0, 1, 2, 2]
    for perm in set(itertools.permutations(base)):
        assert mergesort(list(perm)) == expected


# --- Comparison against the builtin reference on seeded random data ---

@pytest.mark.parametrize("seed", range(20))
@pytest.mark.parametrize("size", [2, 3, 7, 16, 31, 100])
def test_matches_builtin_sorted_on_seeded_random_lists(seed, size):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(size)]
    assert mergesort(arr) == sorted(arr)


def test_large_random_input_matches_sorted():
    rng = random.Random(12345)
    arr = [rng.randint(-10**6, 10**6) for _ in range(5000)]
    assert mergesort(arr) == sorted(arr)


# --- Output properties ---

@pytest.mark.parametrize("arr", [[3, 3, 1, 1, 2], [0, 0, 0], [-1, 4, -1, 4, 2]])
def test_output_is_permutation_of_input(arr):
    result = mergesort(arr)
    assert len(result) == len(arr)
    assert Counter(result) == Counter(arr)


def test_sorting_already_sorted_output_is_unchanged():
    once = mergesort([9, 4, 6, 1, 8, 2])
    assert once == [1, 2, 4, 6, 8, 9]
    assert mergesort(once) == [1, 2, 4, 6, 8, 9]


@pytest.mark.parametrize("arr", [[], [1], [2, 1], [3, 1, 2]])
def test_returns_list_type(arr):
    assert isinstance(mergesort(arr), list)


# --- Input must not be mutated ---

@pytest.mark.parametrize("arr", [[], [1], [2, 1], [5, 3, 8, 1, 9, 2]])
def test_input_list_is_not_mutated(arr):
    original = list(arr)
    mergesort(arr)
    assert arr == original


def test_result_does_not_alias_input_for_multiple_elements():
    arr = [3, 1, 2]
    result = mergesort(arr)
    result.append(99)
    assert arr == [3, 1, 2]


# --- Error conditions ---

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        mergesort(None)


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        mergesort(5)
