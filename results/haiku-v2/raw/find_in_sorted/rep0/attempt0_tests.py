import random

import pytest

from find_in_sorted import find_in_sorted


def assert_valid_result(arr, x, result):
    """Check the spec: an index i with arr[i] == x, or -1 if x is absent."""
    if x in arr:
        assert isinstance(result, int) and not isinstance(result, bool)
        assert 0 <= result < len(arr)
        assert arr[result] == x
    else:
        assert result == -1


# --- Spec example -----------------------------------------------------------

def test_spec_example_returns_3():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


# --- Normal cases with unique values (exact index expected) -----------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3, 4, 5], 1, 0),
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 2, 3, 4, 5], 5, 4),
        ([1, 3, 5, 7, 9, 11], 7, 3),
        ([1, 3, 5, 7, 9, 11], 1, 0),
        ([1, 3, 5, 7, 9, 11], 11, 5),
        ([-10, -5, 0, 5, 10], -10, 0),
        ([-10, -5, 0, 5, 10], 10, 4),
        ([-10, -5, 0, 5, 10], 0, 2),
    ],
)
def test_found_unique_values_exact_index(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


# --- Empty and single-element lists ----------------------------------------

@pytest.mark.parametrize("x", [0, 1, -1, 5, 10**18])
def test_empty_list_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


def test_single_element_found():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, -7, 0])
def test_single_element_not_found(x):
    assert find_in_sorted([7], x) == -1


def test_two_elements_first_and_second():
    assert find_in_sorted([1, 2], 1) == 0
    assert find_in_sorted([1, 2], 2) == 1


# --- Not-found cases ---------------------------------------------------------

@pytest.mark.parametrize("x", [0, 2, 4, 6, 8, -1, 100])
def test_absent_values_return_minus_one(x):
    assert find_in_sorted([1, 3, 5, 7], x) == -1


def test_absent_below_minimum():
    assert find_in_sorted([10, 20, 30, 40, 50], 9) == -1


def test_absent_above_maximum():
    assert find_in_sorted([10, 20, 30, 40, 50], 51) == -1


def test_absent_between_adjacent_elements():
    assert find_in_sorted([10, 20, 30, 40, 50], 25) == -1


# --- Boundary values: first and last positions -------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 15, 16, 17, 31, 32, 33])
def test_first_and_last_element_found(n):
    arr = list(range(n))
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, n - 1) == n - 1


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8, 9, 16, 17])
def test_every_element_found_at_its_index(n):
    arr = list(range(0, 2 * n, 2))
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8, 9, 16, 17])
def test_every_gap_value_not_found(n):
    arr = list(range(0, 2 * n, 2))
    for i in range(n):
        assert find_in_sorted(arr, 2 * i + 1) == -1
    assert find_in_sorted(arr, -1) == -1
    assert find_in_sorted(arr, 2 * n + 1) == -1


# --- Offset ranges (catches wrong start handling) ---------------------------

def test_offset_range_exact_indices():
    arr = list(range(100, 200))
    assert find_in_sorted(arr, 100) == 0
    assert find_in_sorted(arr, 199) == 99
    assert find_in_sorted(arr, 150) == 50


def test_offset_range_absent_values():
    arr = list(range(100, 200))
    assert find_in_sorted(arr, 99) == -1
    assert find_in_sorted(arr, 200) == -1
    assert find_in_sorted(arr, 0) == -1


# --- Duplicates: any index holding x is acceptable --------------------------

def test_spec_duplicates_result_is_valid_index():
    arr = [3, 4, 5, 5, 5, 5, 6]
    assert_valid_result(arr, 5, find_in_sorted(arr, 5))


@pytest.mark.parametrize(
    "arr, x",
    [
        ([5, 5, 5], 5),
        ([2, 2, 2, 2], 2),
        ([1, 2, 2, 3], 2),
        ([1, 1, 2, 2, 3, 3], 1),
        ([1, 1, 2, 2, 3, 3], 3),
        ([4, 4], 4),
        ([0, 0, 0, 0, 0, 0, 0, 0, 1], 0),
        ([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4], 3),
    ],
)
def test_duplicates_return_valid_index(arr, x):
    assert_valid_result(arr, x, find_in_sorted(arr, x))


@pytest.mark.parametrize("n", range(1, 15))
def test_all_equal_values_any_position(n):
    arr = [9] * n
    result = find_in_sorted(arr, 9)
    assert isinstance(result, int)
    assert 0 <= result < n
    assert arr[result] == 9


def test_duplicate_block_not_confused_with_neighbors():
    arr = [1, 2, 4, 4, 4, 8, 9]
    assert find_in_sorted(arr, 3) == -1
    assert find_in_sorted(arr, 5) == -1
    assert_valid_result(arr, 4, find_in_sorted(arr, 4))


# --- Negative and large integers --------------------------------------------

def test_all_negative_values():
    arr = [-50, -40, -30, -20, -10]
    assert find_in_sorted(arr, -50) == 0
    assert find_in_sorted(arr, -10) == 4
    assert find_in_sorted(arr, -30) == 2
    assert find_in_sorted(arr, -35) == -1


def test_zero_handling():
    arr = [-2, -1, 0, 1, 2]
    assert find_in_sorted(arr, 0) == 2
    assert find_in_sorted([0], 0) == 0
    assert find_in_sorted([0], 1) == -1


@pytest.mark.parametrize(
    "x", [2**63 - 1, -(2**63), 2**31, -(2**31) - 1, 10**18, -(10**18)]
)
def test_large_magnitude_values(x):
    arr = sorted({-(2**63), -(2**31) - 1, -(10**18), -1, 0, 1, 2**31, 2**63 - 1, 10**18, x})
    assert find_in_sorted(arr, x) == arr.index(x)


def test_large_magnitude_absent():
    arr = [-(10**18), 0, 10**18]
    assert find_in_sorted(arr, 10**18 - 1) == -1
    assert find_in_sorted(arr, -(10**18) + 1) == -1


# --- Larger inputs (exercise deeper recursion) ------------------------------

def test_large_list_exact_indices():
    arr = list(range(0, 200000, 2))  # 100000 elements
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 199998) == 99999
    assert find_in_sorted(arr, 100000) == 50000
    assert find_in_sorted(arr, 99999) == -1
    assert find_in_sorted(arr, 200000) == -1


# --- Deterministic randomized check against a membership oracle ------------

def test_seeded_random_sorted_lists_match_oracle():
    rng = random.Random(20240601)
    for _ in range(150):
        n = rng.randint(0, 40)
        arr = sorted(rng.randint(-20, 20) for _ in range(n))
        for x in range(-22, 23):
            assert_valid_result(arr, x, find_in_sorted(arr, x))


# --- Input is not mutated and results are repeatable ------------------------

def test_input_list_not_mutated():
    arr = [1, 3, 5, 7, 9]
    snapshot = list(arr)
    find_in_sorted(arr, 5)
    find_in_sorted(arr, 4)
    assert arr == snapshot


def test_repeated_calls_are_consistent():
    arr = [2, 4, 6, 8, 10, 12]
    first = find_in_sorted(arr, 8)
    for _ in range(5):
        assert find_in_sorted(arr, 8) == first == 3


# --- Error conditions --------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)
