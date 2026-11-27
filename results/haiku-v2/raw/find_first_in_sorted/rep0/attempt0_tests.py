import bisect
import random

import pytest

from find_first_in_sorted import find_first_in_sorted


def reference(arr, x):
    """Straightforward oracle: first index of x in sorted arr, or -1."""
    idx = bisect.bisect_left(arr, x)
    if idx < len(arr) and arr[idx] == x:
        return idx
    return -1


# --- Spec example -----------------------------------------------------------

def test_spec_example_returns_first_of_run():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


# --- Normal cases, no duplicates --------------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3, 4, 5], 1, 0),
        ([1, 2, 3, 4, 5], 2, 1),
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 2, 3, 4, 5], 4, 3),
        ([1, 2, 3, 4, 5], 5, 4),
        ([10, 20, 30, 40], 30, 2),
        ([10, 20, 30, 40], 40, 3),
    ],
)
def test_found_unique_values(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# --- Duplicates: must return the FIRST occurrence ---------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([2, 2], 2, 0),
        ([2, 2, 2], 2, 0),
        ([2, 2, 2, 2], 2, 0),
        ([1, 2, 2, 3], 2, 1),
        ([1, 1, 2, 2, 2, 3, 3], 2, 2),
        ([1, 1, 2, 2, 2, 3, 3], 3, 5),
        ([1, 1, 2, 2, 2, 3, 3], 1, 0),
        ([7, 7, 8, 8], 8, 2),
        ([7, 7, 8, 8], 7, 0),
        ([0, 0, 0], 0, 0),
        ([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 4], 3, 2),
        ([5, 5, 5, 5, 5, 6, 6], 6, 5),
        ([-3, -3, -3, -1], -3, 0),
    ],
)
def test_returns_first_occurrence_of_duplicates(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


def test_all_equal_run_returns_zero():
    arr = [4] * 17
    assert find_first_in_sorted(arr, 4) == 0


def test_first_occurrence_not_last_occurrence():
    arr = [1, 5, 5, 5, 9]
    result = find_first_in_sorted(arr, 5)
    assert result == 1
    assert result != 3


def test_run_starting_at_index_one_not_zero():
    arr = [0, 9, 9, 9, 9, 9]
    assert find_first_in_sorted(arr, 9) == 1


def test_run_ending_exactly_at_last_index():
    arr = [1, 2, 3, 4, 4, 4]
    assert find_first_in_sorted(arr, 4) == 3


# --- Not found -----------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 3, 5, 7], 4),
        ([1, 3, 5, 7], 2),
        ([1, 3, 5, 7], 6),
        ([1, 3, 5, 7], 0),
        ([1, 3, 5, 7], 8),
        ([1, 3, 5, 7], -100),
        ([1, 3, 5, 7], 100),
        ([2, 2, 2, 4, 4], 3),
        ([2, 2, 2, 4, 4], 1),
        ([2, 2, 2, 4, 4], 5),
    ],
)
def test_value_not_present_returns_minus_one(arr, x):
    assert find_first_in_sorted(arr, x) == -1


def test_value_smaller_than_all_elements():
    assert find_first_in_sorted([10, 20, 30], 5) == -1


def test_value_larger_than_all_elements():
    assert find_first_in_sorted([10, 20, 30], 35) == -1


# --- Empty and single-element edge cases ------------------------------------

def test_empty_list_returns_minus_one():
    assert find_first_in_sorted([], 5) == -1


def test_empty_list_with_zero_returns_minus_one():
    assert find_first_in_sorted([], 0) == -1


def test_single_element_found():
    assert find_first_in_sorted([7], 7) == 0


def test_single_element_not_found_below():
    assert find_first_in_sorted([7], 6) == -1


def test_single_element_not_found_above():
    assert find_first_in_sorted([7], 8) == -1


# --- Boundary values ---------------------------------------------------------

def test_first_element_is_target():
    assert find_first_in_sorted([1, 2, 3], 1) == 0


def test_last_element_is_target():
    assert find_first_in_sorted([1, 2, 3], 3) == 2


def test_two_element_list_second_found():
    assert find_first_in_sorted([1, 2], 2) == 1


def test_two_element_list_first_found():
    assert find_first_in_sorted([1, 2], 1) == 0


def test_two_element_list_missing():
    assert find_first_in_sorted([1, 2], 3) == -1


# --- Negative numbers and zero ----------------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([-5, -3, -3, 0, 2], -5, 0),
        ([-5, -3, -3, 0, 2], -3, 1),
        ([-5, -3, -3, 0, 2], 0, 3),
        ([-5, -3, -3, 0, 2], 2, 4),
        ([-5, -3, -3, 0, 2], -4, -1),
        ([-2, -1, 0, 1, 2], 0, 2),
        ([-1, 0, 0, 1], 0, 1),
    ],
)
def test_negatives_and_zero(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# --- Large inputs (fast, deterministic) -------------------------------------

def test_large_list_with_runs_of_three():
    arr = [i // 3 for i in range(3000)]  # value k occupies indices 3k..3k+2
    for k in (0, 1, 2, 499, 500, 998, 999):
        assert find_first_in_sorted(arr, k) == 3 * k


def test_large_list_missing_value_in_middle():
    arr = list(range(0, 20000, 2))  # only even numbers
    assert find_first_in_sorted(arr, 9999) == -1
    assert find_first_in_sorted(arr, 10000) == 5000


def test_large_all_duplicates():
    arr = [42] * 50000
    assert find_first_in_sorted(arr, 42) == 0


def test_large_single_value_at_end():
    arr = list(range(50000)) + [50000]
    assert find_first_in_sorted(arr, 50000) == 50000


# --- Result type and side effects -----------------------------------------

def test_result_is_int_when_found():
    result = find_first_in_sorted([1, 2, 2], 2)
    assert isinstance(result, int)
    assert result == 1


def test_result_is_int_when_not_found():
    result = find_first_in_sorted([1, 2, 2], 9)
    assert isinstance(result, int)
    assert result == -1


def test_input_list_not_mutated():
    arr = [1, 2, 2, 3, 5]
    snapshot = list(arr)
    find_first_in_sorted(arr, 2)
    find_first_in_sorted(arr, 4)
    assert arr == snapshot


def test_repeated_calls_are_consistent():
    arr = [1, 1, 2, 2, 2, 3]
    results = [find_first_in_sorted(arr, 2) for _ in range(5)]
    assert results == [2, 2, 2, 2, 2]


# --- Error conditions ------------------------------------------------------

def test_none_array_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


# --- Randomized comparison against an oracle (fixed seed) ------------------

def test_matches_reference_on_random_sorted_arrays():
    rng = random.Random(20240601)
    for _ in range(300):
        size = rng.randint(0, 40)
        arr = sorted(rng.randint(-10, 10) for _ in range(size))
        x = rng.randint(-12, 12)
        assert find_first_in_sorted(arr, x) == reference(arr, x), (arr, x)


def test_matches_reference_on_all_present_values():
    rng = random.Random(777)
    arr = sorted(rng.randint(0, 25) for _ in range(200))
    for x in set(arr):
        assert find_first_in_sorted(arr, x) == reference(arr, x), x
