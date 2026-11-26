import itertools

import pytest

from find_first_in_sorted import find_first_in_sorted


def reference_first_index(arr, x):
    """Straightforward reference taken directly from the spec."""
    for i, v in enumerate(arr):
        if v == x:
            return i
    return -1


# ---------------------------------------------------------------------------
# Normal cases
# ---------------------------------------------------------------------------

def test_spec_example():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 3, 5, 7, 9], 7, 3),
        ([2, 4, 6, 8], 4, 1),
        ([0, 1], 1, 1),
        ([-10, -1, 0, 1, 10], 0, 2),
        ([-5, -3, -3, 0, 4], -3, 1),
        ([1, 2, 2, 3, 3, 3, 4, 4, 4, 4], 2, 1),
        ([1, 2, 2, 3, 3, 3, 4, 4, 4, 4], 3, 3),
        ([1, 2, 2, 3, 3, 3, 4, 4, 4, 4], 4, 6),
        ([1, 1, 1, 2, 2, 2, 3, 3, 3], 2, 3),
    ],
)
def test_found_value_returns_first_occurrence(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# ---------------------------------------------------------------------------
# Edge cases: empty and single-element lists
# ---------------------------------------------------------------------------

def test_empty_list_returns_minus_one():
    assert find_first_in_sorted([], 1) == -1


def test_empty_list_with_zero_returns_minus_one():
    assert find_first_in_sorted([], 0) == -1


def test_single_element_match():
    assert find_first_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [3, 6, 8, 9, -7])
def test_single_element_no_match(x):
    assert find_first_in_sorted([7], x) == -1


# ---------------------------------------------------------------------------
# Boundary values: first, last, below minimum, above maximum
# ---------------------------------------------------------------------------

def test_first_element_unique():
    assert find_first_in_sorted([1, 2, 3], 1) == 0


def test_last_element_unique():
    assert find_first_in_sorted([1, 2, 3], 3) == 2


def test_below_minimum_returns_minus_one():
    assert find_first_in_sorted([1, 2, 3], 0) == -1


def test_above_maximum_returns_minus_one():
    assert find_first_in_sorted([1, 2, 3], 4) == -1


def test_value_in_gap_returns_minus_one():
    assert find_first_in_sorted([1, 3, 5, 7], 4) == -1


def test_value_between_elements_at_ends_returns_minus_one():
    assert find_first_in_sorted([2, 4, 6, 8], 5) == -1


def test_max_value_last_position():
    assert find_first_in_sorted([2, 4, 6, 8], 8) == 3


def test_min_value_first_position():
    assert find_first_in_sorted([2, 4, 6, 8], 2) == 0


# ---------------------------------------------------------------------------
# Duplicates: must always return the lowest index
# ---------------------------------------------------------------------------

def test_all_elements_equal_returns_zero():
    assert find_first_in_sorted([2, 2, 2, 2, 2], 2) == 0


def test_two_equal_elements_returns_zero():
    assert find_first_in_sorted([2, 2], 2) == 0


def test_duplicates_at_start_return_zero():
    assert find_first_in_sorted([4, 5, 5, 5], 4) == 0


def test_duplicates_at_end_return_first_of_run():
    assert find_first_in_sorted([4, 5, 5, 5], 5) == 1


def test_duplicate_run_at_end_of_list():
    assert find_first_in_sorted([1, 1, 1, 2, 2, 2, 3, 3, 3], 3) == 6


def test_duplicate_run_at_start_of_list():
    assert find_first_in_sorted([1, 1, 1, 2, 2, 2, 3, 3, 3], 1) == 0


def test_all_zeros():
    assert find_first_in_sorted([0, 0, 0], 0) == 0


def test_duplicate_run_just_after_midpoint():
    assert find_first_in_sorted([5, 5, 5, 6], 6) == 3


def test_duplicate_run_just_before_midpoint():
    assert find_first_in_sorted([4, 5, 5, 5], 4) == 0


# ---------------------------------------------------------------------------
# Negative numbers and large values
# ---------------------------------------------------------------------------

def test_negative_duplicates_return_first():
    assert find_first_in_sorted([-5, -3, -3, 0, 4], -3) == 1


def test_most_negative_in_list():
    assert find_first_in_sorted([-10, -1, 0, 1, 10], -10) == 0


def test_most_positive_in_list():
    assert find_first_in_sorted([-10, -1, 0, 1, 10], 10) == 4


def test_large_integers():
    arr = [10**12, 10**12 + 1]
    assert find_first_in_sorted(arr, 10**12 + 1) == 1
    assert find_first_in_sorted(arr, 10**12 + 2) == -1


# ---------------------------------------------------------------------------
# Larger inputs
# ---------------------------------------------------------------------------

def test_large_distinct_sequence_middle_value():
    arr = list(range(100000))
    assert find_first_in_sorted(arr, 54321) == 54321


def test_large_distinct_sequence_first_and_last():
    arr = list(range(100000))
    assert find_first_in_sorted(arr, 0) == 0
    assert find_first_in_sorted(arr, 99999) == 99999


def test_large_distinct_sequence_missing_values():
    arr = list(range(100000))
    assert find_first_in_sorted(arr, -1) == -1
    assert find_first_in_sorted(arr, 100000) == -1


def test_large_all_equal_returns_zero():
    assert find_first_in_sorted([7] * 1000, 7) == 0


def test_large_two_blocks_first_block_value():
    arr = [0] * 50000 + [1] * 50000
    assert find_first_in_sorted(arr, 0) == 0


def test_large_two_blocks_second_block_value():
    arr = [0] * 50000 + [1] * 50000
    assert find_first_in_sorted(arr, 1) == 50000


# ---------------------------------------------------------------------------
# Exhaustive small-case comparison against the spec reference
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", range(0, 7))
def test_exhaustive_small_sorted_lists(n):
    values = range(4)
    for combo in itertools.combinations_with_replacement(values, n):
        arr = list(combo)
        for x in range(-1, 6):
            expected = reference_first_index(arr, x)
            assert find_first_in_sorted(arr, x) == expected, (arr, x)


# ---------------------------------------------------------------------------
# Return type and input handling
# ---------------------------------------------------------------------------

def test_return_type_is_int_when_found():
    result = find_first_in_sorted([1, 2, 3], 2)
    assert type(result) is int
    assert result == 1


def test_return_type_is_int_when_not_found():
    result = find_first_in_sorted([1, 2, 3], 9)
    assert type(result) is int
    assert result == -1


def test_input_list_is_not_mutated():
    arr = [1, 2, 2, 3, 3, 3]
    original = list(arr)
    find_first_in_sorted(arr, 3)
    find_first_in_sorted(arr, 0)
    assert arr == original


def test_repeated_calls_are_consistent():
    arr = [1, 2, 2, 3, 3, 3]
    first = find_first_in_sorted(arr, 3)
    second = find_first_in_sorted(arr, 3)
    assert first == second == 3


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_arr_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


def test_non_sequence_arr_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(5, 1)


def test_none_x_with_nonempty_list_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted([1, 2, 3], None)
