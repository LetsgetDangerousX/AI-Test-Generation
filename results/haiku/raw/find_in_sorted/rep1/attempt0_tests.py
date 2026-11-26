import bisect
import random

import pytest

from find_in_sorted import find_in_sorted


def expected_contains(arr, x):
    """Reference membership check using the standard library bisect module."""
    i = bisect.bisect_left(arr, x)
    return i < len(arr) and arr[i] == x


def assert_valid_result(arr, x, result):
    """Result must be -1 when x is absent, otherwise a valid index holding x."""
    assert type(result) is int
    if expected_contains(arr, x):
        assert 0 <= result < len(arr), f"index {result} out of range for {arr!r}"
        assert arr[result] == x, f"arr[{result}]={arr[result]} != {x} in {arr!r}"
    else:
        assert result == -1, f"expected -1 for missing {x} in {arr!r}, got {result}"


# --- Spec example --------------------------------------------------------

def test_spec_example_returns_3():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


# --- Empty input ---------------------------------------------------------

@pytest.mark.parametrize("x", [0, 1, -1, 10**9, -(10**9)])
def test_empty_list_always_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


# --- Single element ------------------------------------------------------

def test_single_element_found_returns_zero():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, 0, -7])
def test_single_element_missing_returns_minus_one(x):
    assert find_in_sorted([7], x) == -1


def test_single_element_negative_found():
    assert find_in_sorted([-3], -3) == 0


# --- Boundary positions: first and last element --------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [1, 2],
        [1, 2, 3],
        [10, 20, 30, 40, 50],
        [-5, -2, 0, 9, 100],
        list(range(0, 1000, 7)),
    ],
)
def test_first_and_last_elements_found(arr):
    assert find_in_sorted(arr, arr[0]) == 0
    assert find_in_sorted(arr, arr[-1]) == len(arr) - 1


@pytest.mark.parametrize(
    "arr",
    [
        [1, 2],
        [1, 2, 3],
        [10, 20, 30, 40, 50],
        [-5, -2, 0, 9, 100],
    ],
)
def test_values_just_outside_range_are_missing(arr):
    assert find_in_sorted(arr, arr[0] - 1) == -1
    assert find_in_sorted(arr, arr[-1] + 1) == -1


# --- Missing values in the middle ----------------------------------------

@pytest.mark.parametrize(
    "arr, x",
    [
        ([2, 4, 6, 8], 5),
        ([2, 4, 6, 8], 3),
        ([2, 4, 6, 8], 7),
        ([1, 3, 5, 7, 9, 11], 4),
        ([1, 3, 5, 7, 9, 11], 10),
        ([0, 100, 200], 150),
        ([-10, -5, 0, 5, 10], -7),
        ([-10, -5, 0, 5, 10], 3),
    ],
)
def test_missing_value_between_elements_returns_minus_one(arr, x):
    assert find_in_sorted(arr, x) == -1


def test_value_below_minimum_returns_minus_one():
    assert find_in_sorted([2, 4, 6], 1) == -1


def test_value_above_maximum_returns_minus_one():
    assert find_in_sorted([2, 4, 6], 7) == -1


# --- Exact index for unique values ---------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3, 4, 5], 1, 0),
        ([1, 2, 3, 4, 5], 2, 1),
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 2, 3, 4, 5], 4, 3),
        ([1, 2, 3, 4, 5], 5, 4),
        ([-4, -1, 0, 6, 11, 20], 11, 4),
        ([-4, -1, 0, 6, 11, 20], -4, 0),
        ([-4, -1, 0, 6, 11, 20], 0, 2),
    ],
)
def test_unique_values_return_exact_index(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


# --- Exhaustive small sizes ----------------------------------------------

@pytest.mark.parametrize("n", range(1, 26))
def test_exhaustive_present_and_absent_for_small_sizes(n):
    arr = list(range(0, 2 * n, 2))  # 0, 2, 4, ..., 2n-2 (all unique)
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i
    for v in range(-1, 2 * n):
        if v % 2 == 1:
            assert find_in_sorted(arr, v) == -1
    assert find_in_sorted(arr, -2) == -1
    assert find_in_sorted(arr, 2 * n) == -1


# --- Duplicates ----------------------------------------------------------

def test_spec_duplicate_run_result_is_valid_occurrence():
    arr = [3, 4, 5, 5, 5, 5, 6]
    result = find_in_sorted(arr, 5)
    assert 2 <= result <= 5
    assert arr[result] == 5


@pytest.mark.parametrize(
    "arr, x",
    [
        ([5, 5], 5),
        ([5, 5, 5], 5),
        ([1, 2, 2, 2, 3], 2),
        ([1, 1, 2, 3, 3], 1),
        ([1, 1, 2, 3, 3], 3),
        ([1, 2, 3, 3, 3, 3, 3, 3, 4], 3),
        ([-2, -2, -2, 0], -2),
        ([0, 1, 1, 1, 1, 1, 1, 1], 1),
    ],
)
def test_duplicate_values_return_valid_occurrence(arr, x):
    assert_valid_result(arr, x, find_in_sorted(arr, x))


@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 9, 16, 33])
def test_all_equal_elements_return_index_in_range(n):
    arr = [4] * n
    result = find_in_sorted(arr, 4)
    assert 0 <= result < n
    assert arr[result] == 4


def test_duplicates_with_value_missing_returns_minus_one():
    assert find_in_sorted([1, 2, 2, 2, 3], 4) == -1
    assert find_in_sorted([1, 2, 2, 2, 3], 0) == -1


# --- Negative numbers and zero -------------------------------------------

def test_negative_and_zero_values():
    arr = [-100, -50, -1, 0, 1, 50, 100]
    assert find_in_sorted(arr, -100) == 0
    assert find_in_sorted(arr, -1) == 2
    assert find_in_sorted(arr, 0) == 3
    assert find_in_sorted(arr, 100) == 6
    assert find_in_sorted(arr, -2) == -1
    assert find_in_sorted(arr, 2) == -1


# --- Return type ---------------------------------------------------------

@pytest.mark.parametrize("arr, x", [([1, 2, 3], 2), ([1, 2, 3], 9), ([], 1)])
def test_return_type_is_int_not_bool(arr, x):
    result = find_in_sorted(arr, x)
    assert type(result) is int


# --- Input is not mutated ------------------------------------------------

def test_input_list_is_not_mutated():
    arr = [1, 3, 3, 5, 7, 9]
    original = list(arr)
    find_in_sorted(arr, 3)
    find_in_sorted(arr, 4)
    assert arr == original


# --- Error conditions ----------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


# --- Larger inputs -------------------------------------------------------

def test_large_list_unique_values():
    n = 100_000
    arr = list(range(0, 2 * n, 2))
    for i in (0, 1, 2, n // 2, n - 2, n - 1):
        assert find_in_sorted(arr, arr[i]) == i
    assert find_in_sorted(arr, 1) == -1
    assert find_in_sorted(arr, -1) == -1
    assert find_in_sorted(arr, 2 * n) == -1


# --- Randomized cross-check against a bisect oracle (fixed seed) ---------

def test_random_sorted_lists_match_reference():
    rng = random.Random(20240601)
    for _ in range(300):
        size = rng.randint(0, 40)
        arr = sorted(rng.randint(-20, 20) for _ in range(size))
        x = rng.randint(-25, 25)
        assert_valid_result(arr, x, find_in_sorted(arr, x))
