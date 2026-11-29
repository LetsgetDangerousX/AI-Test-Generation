import random

import pytest

from find_first_in_sorted import find_first_in_sorted


def reference_first_index(arr, x):
    """Stdlib-based oracle: list.index returns the lowest matching index."""
    try:
        return arr.index(x)
    except ValueError:
        return -1


# --- Spec example -----------------------------------------------------------

def test_spec_example_returns_first_of_duplicate_run():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


# --- Normal cases -----------------------------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3, 4, 5], 1, 0),
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 2, 3, 4, 5], 5, 4),
        ([10, 20, 30], 20, 1),
        ([-5, -3, 0, 2, 9], -3, 1),
        ([-5, -3, 0, 2, 9], 0, 2),
        ([-5, -3, 0, 2, 9], 9, 4),
    ],
)
def test_find_unique_values(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 1, 2, 3], 1, 0),
        ([1, 2, 2, 3], 2, 1),
        ([1, 2, 3, 3], 3, 2),
        ([7, 7, 7, 7], 7, 0),
        ([0, 4, 4], 4, 1),
        ([2, 2, 9, 9, 9, 9, 9, 9, 9], 9, 2),
        ([-2, -2, -1, -1], -1, 2),
    ],
)
def test_find_returns_first_index_among_duplicates(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# --- Not found --------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 2, 3], 0),       # below minimum
        ([1, 2, 3], 4),       # above maximum
        ([1, 3, 5], 2),       # between values
        ([1, 3, 5], 4),
        ([1, 1, 3, 3], 2),    # between duplicate runs
        ([-10, -5, 5], 0),
        ([2, 4, 6, 8], 5),
    ],
)
def test_value_not_present_returns_minus_one(arr, x):
    assert find_first_in_sorted(arr, x) == -1


# --- Empty and single-element lists ----------------------------------------

def test_empty_list_returns_minus_one():
    assert find_first_in_sorted([], 0) == -1


def test_empty_list_any_value_returns_minus_one():
    assert find_first_in_sorted([], 123456) == -1


def test_single_element_found():
    assert find_first_in_sorted([42], 42) == 0


@pytest.mark.parametrize("x", [41, 43, 0, -42])
def test_single_element_not_found(x):
    assert find_first_in_sorted([42], x) == -1


# --- Boundary values --------------------------------------------------------

def test_two_element_equal_returns_zero():
    assert find_first_in_sorted([1, 1], 1) == 0


def test_two_element_second_found():
    assert find_first_in_sorted([1, 2], 2) == 1


def test_two_element_first_found():
    assert find_first_in_sorted([1, 2], 1) == 0


def test_all_equal_large_run_returns_zero():
    assert find_first_in_sorted([5] * 1000, 5) == 0


def test_target_is_last_of_long_run_of_distinct_prefix():
    arr = list(range(500)) + [999]
    assert find_first_in_sorted(arr, 999) == 500


def test_value_equal_to_minimum_with_duplicates_at_start():
    assert find_first_in_sorted([0, 0, 0, 1, 2], 0) == 0


def test_value_equal_to_maximum_with_duplicates_at_end():
    assert find_first_in_sorted([0, 1, 2, 2, 2], 2) == 2


@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_every_position_unique_sequence(n):
    arr = list(range(n))
    for i in range(n):
        assert find_first_in_sorted(arr, i) == i


@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_first_occurrence_of_block_at_every_offset(n):
    # Block of value 1 of length 2 placed at every start position.
    for start in range(n - 1):
        arr = [0] * start + [1, 1] + [2] * (n - start - 2)
        assert find_first_in_sorted(arr, 1) == start, (n, start)


# --- Non-matching neighbours of a duplicate run ----------------------------

def test_first_occurrence_not_last_occurrence():
    arr = [4, 4, 4, 4]
    assert find_first_in_sorted(arr, 4) != 3
    assert find_first_in_sorted(arr, 4) == 0


def test_does_not_return_middle_duplicate():
    arr = [1, 2, 5, 5, 5, 5, 5, 9]
    assert find_first_in_sorted(arr, 5) == 2


# --- Input must not be mutated ---------------------------------------------

def test_input_list_not_mutated():
    arr = [1, 2, 2, 2, 3, 7]
    snapshot = list(arr)
    find_first_in_sorted(arr, 2)
    find_first_in_sorted(arr, 8)
    assert arr == snapshot


# --- Exhaustive comparison against stdlib oracle ---------------------------

def test_exhaustive_small_sorted_lists_match_oracle():
    rng = random.Random(12345)
    for n in range(0, 25):
        for _ in range(20):
            arr = sorted(rng.randint(-5, 5) for _ in range(n))
            for x in range(-7, 8):
                assert find_first_in_sorted(arr, x) == reference_first_index(arr, x), (
                    arr,
                    x,
                )


def test_randomized_larger_lists_match_oracle_fixed_seed():
    rng = random.Random(2024)
    for _ in range(50):
        n = rng.randint(50, 300)
        arr = sorted(rng.randint(0, 40) for _ in range(n))
        for x in range(-1, 42):
            assert find_first_in_sorted(arr, x) == reference_first_index(arr, x)


# --- Large input -----------------------------------------------------------

def test_large_list_each_value_first_index():
    # Each value v occupies indices 3*v .. 3*v+2, so first index is 3*v.
    arr = [i // 3 for i in range(90000)]
    for v in (0, 1, 2, 100, 15000, 29999):
        assert find_first_in_sorted(arr, v) == 3 * v


def test_large_list_missing_values_return_minus_one():
    arr = [i // 3 for i in range(90000)]
    assert find_first_in_sorted(arr, -1) == -1
    assert find_first_in_sorted(arr, 30000) == -1
    assert find_first_in_sorted(arr, 10**9) == -1


# --- Error conditions ------------------------------------------------------

def test_none_array_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted([1, 2, 3], "2")
