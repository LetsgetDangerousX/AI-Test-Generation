import random
from collections import Counter

import pytest

from quicksort import quicksort


# --- Empty and single-element inputs ---

def test_empty_list_returns_empty_list():
    assert quicksort([]) == []


@pytest.mark.parametrize("value", [0, 1, -1, 42, 10**18, -(10**18)])
def test_single_element_returned_unchanged(value):
    assert quicksort([value]) == [value]


# --- Small fixed cases with exact expected output ---

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([3, 1, 2], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([5, 3, 8, 1, 9, 2], [1, 2, 3, 5, 8, 9]),
        ([0, -1, 1], [-1, 0, 1]),
        ([-3, -1, -2], [-3, -2, -1]),
        ([10, -10, 0, 10, -10], [-10, -10, 0, 10, 10]),
    ],
)
def test_small_known_cases(arr, expected):
    assert quicksort(arr) == expected


# --- Duplicates ---

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([7, 7], [7, 7]),
        ([4, 4, 4, 4], [4, 4, 4, 4]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([1, 2, 1, 2, 1], [1, 1, 1, 2, 2]),
        ([0, 0, -1, 0, -1], [-1, -1, 0, 0, 0]),
        ([5, 1, 5, 1, 5, 1], [1, 1, 1, 5, 5, 5]),
    ],
)
def test_duplicates_are_preserved_and_sorted(arr, expected):
    assert quicksort(arr) == expected


def test_all_equal_large_list():
    arr = [9] * 100
    assert quicksort(arr) == [9] * 100


# --- Already sorted / reverse sorted ---

@pytest.mark.parametrize("n", [2, 3, 10, 50, 200])
def test_already_sorted_ascending(n):
    arr = list(range(n))
    assert quicksort(arr) == list(range(n))


@pytest.mark.parametrize("n", [2, 3, 10, 50, 200])
def test_reverse_sorted(n):
    arr = list(range(n, 0, -1))
    assert quicksort(arr) == list(range(1, n + 1))


# --- Pivot-position sensitivity (first element is the pivot) ---

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([0, 9, 8, 7], [0, 7, 8, 9]),          # smallest first
        ([9, 0, 8, 7], [0, 7, 8, 9]),          # largest first
        ([5, 1, 2, 3, 4, 6, 7], [1, 2, 3, 4, 5, 6, 7]),  # middle pivot
        ([1, 9, 2, 8, 3, 7], [1, 2, 3, 7, 8, 9]),
    ],
)
def test_pivot_position_variants(arr, expected):
    assert quicksort(arr) == expected


# --- Boundary values ---

def test_extreme_values_64_bit_range():
    lo, hi = -(2**63), 2**63 - 1
    arr = [hi, 0, lo, hi, lo]
    assert quicksort(arr) == [lo, lo, 0, hi, hi]


def test_very_large_ints_beyond_64_bits():
    big = 10**30
    arr = [big, -big, 0, big + 1, -big - 1]
    assert quicksort(arr) == [-big - 1, -big, 0, big, big + 1]


def test_zero_and_negative_zero_boundary():
    arr = [0, -0, 0]
    assert quicksort(arr) == [0, 0, 0]


# --- Output properties ---

def test_returns_list_type():
    assert isinstance(quicksort([3, 1, 2]), list)
    assert isinstance(quicksort([]), list)


def test_empty_input_returns_new_list_object():
    arr = []
    result = quicksort(arr)
    assert result == []
    assert result is not arr


def test_non_empty_returns_new_list_object():
    arr = [2, 1]
    result = quicksort(arr)
    assert result == [1, 2]
    assert result is not arr


def test_input_list_is_not_mutated():
    arr = [5, 3, 9, 1, 3]
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot


def test_input_not_mutated_when_already_sorted():
    arr = [1, 2, 3, 4]
    quicksort(arr)
    assert arr == [1, 2, 3, 4]


def test_output_length_matches_input():
    arr = [4, 1, 4, 2, 8, 0]
    assert len(quicksort(arr)) == len(arr)


def test_output_is_permutation_of_input():
    arr = [6, 2, 6, -1, 0, 2, 9]
    assert Counter(quicksort(arr)) == Counter(arr)


def test_output_is_non_decreasing():
    arr = [13, -4, 7, 7, 0, 22, -9, 3]
    result = quicksort(arr)
    assert all(result[i] <= result[i + 1] for i in range(len(result) - 1))


def test_idempotent_on_sorted_output():
    arr = [8, 3, 5, 1, 9, 2]
    once = quicksort(arr)
    assert quicksort(once) == once


# --- Comparison against the reference implementation ---

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 42, 1234])
def test_random_lists_match_builtin_sorted(seed):
    rng = random.Random(seed)
    for _ in range(30):
        n = rng.randint(0, 60)
        arr = [rng.randint(-100, 100) for _ in range(n)]
        assert quicksort(arr) == sorted(arr)


def test_random_wide_range_matches_builtin_sorted():
    rng = random.Random(2024)
    arr = [rng.randint(-(10**12), 10**12) for _ in range(150)]
    assert quicksort(arr) == sorted(arr)


# --- Error conditions ---

def test_mixed_int_and_str_raises_type_error():
    with pytest.raises(TypeError):
        quicksort([1, "a"])


def test_str_pivot_with_int_elements_raises_type_error():
    with pytest.raises(TypeError):
        quicksort(["a", 1])


def test_mixed_int_and_none_raises_type_error():
    with pytest.raises(TypeError):
        quicksort([3, None, 1])
