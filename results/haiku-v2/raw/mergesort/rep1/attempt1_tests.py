import copy
import random
from collections import Counter

import pytest

from mergesort import mergesort


# ---------- Normal cases ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([3, 1, 2], [1, 2, 3]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([2, 1, 4, 3], [1, 2, 3, 4]),
        ([10, -1, 0, 7, -5], [-5, -1, 0, 7, 10]),
        ([0, 0, 0], [0, 0, 0]),
        ([7, 7, 7, 7], [7, 7, 7, 7]),
        ([2, 1, 2, 1, 2], [1, 1, 2, 2, 2]),
        ([-3, -1, -2], [-3, -2, -1]),
        ([4, 2, 4, 2], [2, 2, 4, 4]),
    ],
)
def test_sorts_small_known_lists(arr, expected):
    assert mergesort(arr) == expected


# ---------- Edge cases: empty and singleton ----------

def test_empty_list_returns_empty_list():
    assert mergesort([]) == []


@pytest.mark.parametrize("value", [0, 1, -1, 42, 10**18, -(10**18)])
def test_single_element_returned_unchanged(value):
    assert mergesort([value]) == [value]


def test_empty_result_is_list_type():
    assert isinstance(mergesort([]), list)


def test_single_element_result_is_list_type():
    assert isinstance(mergesort([9]), list)


# ---------- Two-element boundary cases ----------

def test_two_elements_already_ordered():
    assert mergesort([1, 2]) == [1, 2]


def test_two_elements_reversed():
    assert mergesort([2, 1]) == [1, 2]


def test_two_equal_elements():
    assert mergesort([5, 5]) == [5, 5]


def test_two_elements_negative_and_positive():
    assert mergesort([3, -3]) == [-3, 3]


# ---------- Length boundaries around odd/even splits ----------

@pytest.mark.parametrize("n", [3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_reverse_sorted_at_split_boundaries(n):
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


@pytest.mark.parametrize("n", [3, 4, 5, 6, 7, 8, 9, 15, 16, 17])
def test_sorted_input_at_split_boundaries(n):
    arr = list(range(n))
    assert mergesort(arr) == arr


@pytest.mark.parametrize("n", [3, 5, 7, 9, 11])
def test_odd_length_min_at_end(n):
    arr = list(range(1, n)) + [0]
    assert mergesort(arr) == list(range(n))


@pytest.mark.parametrize("n", [4, 6, 8, 10])
def test_even_length_max_at_front(n):
    # The maximum value is n, not n-1, so the expected list ends with n.
    arr = [n] + list(range(n - 1))
    assert mergesort(arr) == list(range(n - 1)) + [n]


# ---------- Merge tail handling (leftover elements from one side) ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3, 0], [0, 1, 2, 3]),      # right half contributes the smallest value
        ([0, 2, 3, 1], [0, 1, 2, 3]),      # left half leftovers after right exhausted
        ([5, 6, 7, 8, 1], [1, 5, 6, 7, 8]),
        ([1, 8, 7, 6, 5], [1, 5, 6, 7, 8]),
        ([9, 0], [0, 9]),
        ([2, 2, 1, 1], [1, 1, 2, 2]),
    ],
)
def test_merge_handles_leftover_elements_on_either_side(arr, expected):
    assert mergesort(arr) == expected


def test_merge_when_all_left_values_precede_right_values():
    arr = [1, 2, 3, 4, 5, 6, 7, 8]
    assert mergesort(arr) == arr


def test_merge_when_all_right_values_precede_left_values():
    arr = [5, 6, 7, 8, 1, 2, 3, 4]
    assert mergesort(arr) == [1, 2, 3, 4, 5, 6, 7, 8]


# ---------- Duplicates and ties ----------

def test_many_duplicates_preserve_multiplicity():
    arr = [3, 1, 3, 2, 1, 3, 2, 1]
    result = mergesort(arr)
    assert result == [1, 1, 1, 2, 2, 3, 3, 3]


def test_all_negative_duplicates():
    assert mergesort([-1, -1, -2, -2, -1]) == [-2, -2, -1, -1, -1]


# ---------- Extreme and boundary integer values ----------

def test_extreme_large_and_small_values():
    big = 10**18
    arr = [big, -big, 0, big - 1, -big + 1]
    assert mergesort(arr) == [-big, -big + 1, 0, big - 1, big]


def test_zero_and_negative_one_ordering():
    assert mergesort([0, -1, 1]) == [-1, 0, 1]


def test_min_and_max_like_values_in_middle():
    arr = [5, 10**12, -10**12, 0, 5]
    assert mergesort(arr) == [-10**12, 0, 5, 5, 10**12]


# ---------- Properties: comparison with reference, permutation ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
def test_matches_builtin_sorted_on_seeded_random_lists(seed):
    rng = random.Random(seed)
    size = rng.randint(0, 200)
    arr = [rng.randint(-1000, 1000) for _ in range(size)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [11, 12, 13])
def test_output_is_permutation_of_input(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(120)]
    result = mergesort(arr)
    assert Counter(result) == Counter(arr)
    assert len(result) == len(arr)


@pytest.mark.parametrize("seed", [21, 22, 23])
def test_output_is_nondecreasing(seed):
    rng = random.Random(seed)
    arr = [rng.randint(0, 20) for _ in range(90)]
    result = mergesort(arr)
    for a, b in zip(result, result[1:]):
        assert a <= b


def test_sorting_is_idempotent():
    arr = [9, 3, 7, 1, 8, 2]
    once = mergesort(arr)
    assert mergesort(once) == once


def test_sorting_sorted_output_returns_same_values():
    arr = [4, 1, 3, 2]
    assert mergesort(mergesort(arr)) == [1, 2, 3, 4]


# ---------- Input must not be mutated ----------

@pytest.mark.parametrize(
    "arr",
    [
        [3, 1, 2],
        [5, 4, 3, 2, 1],
        [1, 1, 1],
        [2, 1],
        [1],
        [],
    ],
)
def test_input_list_is_not_mutated(arr):
    original = copy.copy(arr)
    mergesort(arr)
    assert arr == original


def test_repeated_calls_on_same_input_give_same_result():
    arr = [6, 2, 9, 4, 1]
    first = mergesort(arr)
    second = mergesort(arr)
    assert first == second == [1, 2, 4, 6, 9]


# ---------- Result independence ----------

def test_result_is_new_list_for_multi_element_input():
    arr = [2, 1, 3]
    result = mergesort(arr)
    assert result is not arr


def test_modifying_result_does_not_change_input():
    arr = [3, 1, 2]
    result = mergesort(arr)
    result.append(99)
    assert arr == [3, 1, 2]


# ---------- Larger inputs ----------

def test_larger_reverse_sorted_list():
    n = 2000
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


def test_larger_list_with_many_duplicates():
    rng = random.Random(99)
    arr = [rng.randint(0, 4) for _ in range(1500)]
    assert mergesort(arr) == sorted(arr)


# ---------- Error conditions ----------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        mergesort(None)


@pytest.mark.parametrize("bad", [5, 0, 3.14])
def test_non_sequence_scalar_raises_type_error(bad):
    with pytest.raises(TypeError):
        mergesort(bad)


def test_mixed_int_and_str_raises_type_error():
    with pytest.raises(TypeError):
        mergesort([1, "a", 2])


def test_mixed_int_and_none_raises_type_error():
    with pytest.raises(TypeError):
        mergesort([3, None, 1])
