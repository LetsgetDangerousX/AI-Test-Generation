import copy
import random

import pytest

from find_in_sorted import find_in_sorted


# --- Spec example -----------------------------------------------------------

def test_spec_example_duplicates_returns_index_3():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


# --- Empty and single-element lists -----------------------------------------

def test_empty_list_returns_minus_one():
    assert find_in_sorted([], 0) == -1


@pytest.mark.parametrize("x", [-1, 0, 1, 10**9])
def test_empty_list_any_value_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


def test_single_element_found_returns_zero():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [-100, 6, 8, 100])
def test_single_element_missing_returns_minus_one(x):
    assert find_in_sorted([7], x) == -1


# --- Two-element boundaries --------------------------------------------------

def test_two_elements_first_found():
    assert find_in_sorted([1, 2], 1) == 0


def test_two_elements_second_found():
    assert find_in_sorted([1, 2], 2) == 1


@pytest.mark.parametrize("x", [0, 1.5, 3])
def test_two_elements_missing(x):
    assert find_in_sorted([1, 2], x) == -1


# --- Every element of every small list is found at its exact index ----------

@pytest.mark.parametrize("n", range(1, 21))
def test_every_element_found_at_exact_index(n):
    arr = [2 * i for i in range(n)]
    for i, value in enumerate(arr):
        assert find_in_sorted(arr, value) == i, f"n={n}, value={value}"


@pytest.mark.parametrize("n", range(1, 21))
def test_gaps_and_out_of_range_values_missing(n):
    arr = [2 * i for i in range(n)]
    for i in range(n):
        assert find_in_sorted(arr, 2 * i + 1) == -1, f"n={n}, gap after {2 * i}"
    assert find_in_sorted(arr, -1) == -1
    assert find_in_sorted(arr, 2 * n) == -1
    assert find_in_sorted(arr, 2 * n + 1) == -1


# --- First and last elements of various sizes --------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 9, 16, 17, 31, 32, 33])
def test_first_and_last_elements_found(n):
    arr = list(range(100, 100 + n))
    assert find_in_sorted(arr, arr[0]) == 0
    assert find_in_sorted(arr, arr[-1]) == n - 1


@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 9, 16, 17, 31, 32, 33])
def test_values_just_outside_bounds_missing(n):
    arr = list(range(100, 100 + n))
    assert find_in_sorted(arr, arr[0] - 1) == -1
    assert find_in_sorted(arr, arr[-1] + 1) == -1


# --- Negative numbers and zero -----------------------------------------------

def test_negative_and_zero_values_found():
    arr = [-5, -3, 0, 4, 9]
    assert find_in_sorted(arr, -5) == 0
    assert find_in_sorted(arr, -3) == 1
    assert find_in_sorted(arr, 0) == 2
    assert find_in_sorted(arr, 4) == 3
    assert find_in_sorted(arr, 9) == 4


@pytest.mark.parametrize("x", [-6, -4, -1, 1, 5, 10])
def test_negative_and_zero_list_missing_values(x):
    assert find_in_sorted([-5, -3, 0, 4, 9], x) == -1


# --- Duplicates: any index holding x is acceptable per spec -----------------

@pytest.mark.parametrize(
    "arr, x, valid_indices",
    [
        ([1, 2, 2, 2, 3], 2, {1, 2, 3}),
        ([5, 5], 5, {0, 1}),
        ([5, 5, 5], 5, {0, 1, 2}),
        ([1, 1, 1, 1, 1, 1, 1], 1, set(range(7))),
        ([0, 2, 2, 4, 4, 4, 6], 4, {3, 4, 5}),
    ],
)
def test_duplicates_return_an_index_holding_x(arr, x, valid_indices):
    result = find_in_sorted(arr, x)
    assert result in valid_indices
    assert arr[result] == x


def test_duplicates_do_not_hide_unique_neighbours():
    arr = [1, 2, 2, 3, 4]
    assert find_in_sorted(arr, 1) == 0
    assert find_in_sorted(arr, 4) == 4
    assert find_in_sorted(arr, 3) == 3


# --- Larger inputs ------------------------------------------------------------

def test_large_list_exact_indices():
    arr = list(range(0, 20000, 2))  # 10000 elements, values 0,2,...,19998
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 10000) == 5000
    assert find_in_sorted(arr, 19998) == 9999


def test_large_list_missing_values():
    arr = list(range(0, 20000, 2))
    assert find_in_sorted(arr, 19999) == -1
    assert find_in_sorted(arr, -2) == -1
    assert find_in_sorted(arr, 1) == -1


def test_large_contiguous_list_every_32nd_element():
    arr = list(range(5000))
    for i in range(0, 5000, 32):
        assert find_in_sorted(arr, i) == i
    assert find_in_sorted(arr, 4999) == 4999
    assert find_in_sorted(arr, 5000) == -1


# --- Randomized cross-check with a fixed seed --------------------------------

def test_matches_membership_on_seeded_random_inputs():
    rng = random.Random(12345)
    for _ in range(300):
        size = rng.randint(0, 50)
        arr = sorted(rng.sample(range(-60, 61), size))
        x = rng.randint(-70, 70)
        result = find_in_sorted(arr, x)
        if x in arr:
            assert 0 <= result < len(arr), (arr, x, result)
            assert arr[result] == x, (arr, x, result)
        else:
            assert result == -1, (arr, x, result)


# --- Return value and input handling -----------------------------------------

def test_return_type_is_int_for_found_and_missing():
    arr = [1, 3, 5]
    assert type(find_in_sorted(arr, 3)) is int
    assert type(find_in_sorted(arr, 4)) is int


def test_input_list_is_not_mutated():
    arr = [1, 3, 5, 7, 9, 11]
    original = copy.deepcopy(arr)
    find_in_sorted(arr, 7)
    find_in_sorted(arr, 4)
    assert arr == original


def test_repeated_calls_are_consistent():
    arr = [2, 4, 6, 8, 10]
    first = [find_in_sorted(arr, v) for v in range(0, 12)]
    second = [find_in_sorted(arr, v) for v in range(0, 12)]
    assert first == second
    assert first == [-1, -1, 0, -1, 1, -1, 2, -1, 3, -1, 4, -1]


# --- Error conditions ---------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(["a", "b"], 1)
