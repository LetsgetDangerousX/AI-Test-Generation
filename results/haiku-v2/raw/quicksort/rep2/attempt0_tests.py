import itertools
import random
import sys
from collections import Counter

import pytest

from quicksort import quicksort


# --- Empty and single-element inputs ---

def test_empty_list_returns_empty_list():
    assert quicksort([]) == []


def test_empty_list_result_is_a_new_list():
    original = []
    result = quicksort(original)
    assert result == []
    assert result is not original


@pytest.mark.parametrize(
    "value",
    [0, 1, -1, 42, -42, sys.maxsize, -sys.maxsize - 1],
)
def test_single_element_is_returned_unchanged(value):
    assert quicksort([value]) == [value]


# --- Two-element inputs ---

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([5, 5], [5, 5]),
        ([0, -1], [-1, 0]),
        ([-1, 0], [-1, 0]),
        ([10, -10], [-10, 10]),
    ],
)
def test_two_element_lists(arr, expected):
    assert quicksort(arr) == expected


# --- Every ordering of small inputs ---

@pytest.mark.parametrize("perm", list(itertools.permutations([1, 2, 3])))
def test_all_permutations_of_three_distinct_values(perm):
    assert quicksort(list(perm)) == [1, 2, 3]


def test_all_permutations_of_multiset_with_duplicates():
    base = [1, 2, 2, 3]
    expected = [1, 2, 2, 3]
    for perm in set(itertools.permutations(base)):
        assert quicksort(list(perm)) == expected


# --- Structured inputs ---

@pytest.mark.parametrize("n", [3, 4, 10, 50, 200, 500])
def test_already_sorted_ascending(n):
    arr = list(range(n))
    assert quicksort(arr) == arr


@pytest.mark.parametrize("n", [3, 4, 10, 50, 200, 500])
def test_reverse_sorted_descending(n):
    arr = list(range(n, 0, -1))
    assert quicksort(arr) == list(range(1, n + 1))


def test_all_elements_equal():
    assert quicksort([7] * 10) == [7] * 10


def test_all_zeros():
    assert quicksort([0, 0, 0, 0]) == [0, 0, 0, 0]


def test_duplicates_are_preserved_and_grouped():
    assert quicksort([3, 1, 3, 2, 3, 1]) == [1, 1, 2, 3, 3, 3]


def test_pivot_value_repeated_among_others():
    assert quicksort([2, 2, 1, 2, 3, 2]) == [1, 2, 2, 2, 2, 3]


def test_minimum_at_end():
    assert quicksort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]


def test_maximum_at_start():
    assert quicksort([9, 1, 5, 3, 7]) == [1, 3, 5, 7, 9]


def test_first_element_is_minimum():
    assert quicksort([1, 9, 4, 6, 2]) == [1, 2, 4, 6, 9]


def test_first_element_is_maximum():
    assert quicksort([9, 1, 4, 6, 2]) == [1, 2, 4, 6, 9]


def test_middle_pivot_value():
    assert quicksort([4, 1, 7, 3, 5, 2, 6]) == [1, 2, 3, 4, 5, 6, 7]


# --- Negatives, zero, and sign mixing ---

def test_negative_values_sorted():
    assert quicksort([-3, -1, -2, -10, -5]) == [-10, -5, -3, -2, -1]


def test_mixed_sign_values_with_zero():
    assert quicksort([-3, -1, -2, 0, 2, 1]) == [-3, -2, -1, 0, 1, 2]


def test_zero_among_negatives_and_positives():
    assert quicksort([0, -1, 1, 0, -1, 1]) == [-1, -1, 0, 0, 1, 1]


# --- Large and extreme values ---

def test_large_magnitude_integers():
    big = 10 ** 18
    assert quicksort([big, -big, 0, big]) == [-big, 0, big, big]


def test_system_integer_extremes():
    lo = -sys.maxsize - 1
    hi = sys.maxsize
    assert quicksort([hi, 0, lo, hi, lo]) == [lo, lo, 0, hi, hi]


# --- Booleans (subclass of int) ---

def test_booleans_sorted_as_integers():
    assert quicksort([True, False, True, False]) == [False, False, True, True]


# --- Error conditions ---

@pytest.mark.parametrize(
    "arr",
    [
        [1, "a"],
        ["a", 1],
        [3, "x", 2],
        [1, None],
        [None, 1],
        [2, 1.5, "b"],
    ],
)
def test_mixed_incomparable_types_raise_type_error(arr):
    with pytest.raises(TypeError):
        quicksort(arr)


# --- Properties ---

def test_input_list_is_not_mutated():
    arr = [3, 1, 2, 5, 4]
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot


def test_result_is_a_list():
    assert isinstance(quicksort([2, 1]), list)


def test_result_is_a_new_object_for_nonempty_input():
    arr = [2, 1, 3]
    result = quicksort(arr)
    assert result == [1, 2, 3]
    assert result is not arr


def test_idempotent_on_its_own_output():
    arr = [5, -2, 9, 0, 5, 3]
    once = quicksort(arr)
    assert quicksort(once) == once


@pytest.mark.parametrize("size", range(0, 40))
def test_matches_builtin_sorted_on_seeded_random_input(size):
    rng = random.Random(1000 + size)
    arr = [rng.randint(-100, 100) for _ in range(size)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("size", range(0, 40))
def test_output_is_permutation_of_input(size):
    rng = random.Random(2000 + size)
    arr = [rng.randint(-5, 5) for _ in range(size)]
    result = quicksort(arr)
    assert Counter(result) == Counter(arr)
    assert len(result) == len(arr)


def test_output_is_nondecreasing():
    rng = random.Random(3000)
    arr = [rng.randint(0, 50) for _ in range(200)]
    result = quicksort(arr)
    for left, right in zip(result, result[1:]):
        assert left <= right
