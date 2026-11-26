import itertools

import pytest

from find_first_in_sorted import find_first_in_sorted


def reference(arr, x):
    """Oracle: list.index returns the first occurrence in a sorted list."""
    try:
        return arr.index(x)
    except ValueError:
        return -1


# ---------- Spec example and basic normal cases ----------

def test_spec_example_returns_first_duplicate():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3, 4, 5], 1, 0),
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 2, 3, 4, 5], 5, 4),
        ([1, 2, 3, 4, 5], 2, 1),
        ([1, 2, 3, 4, 5], 4, 3),
    ],
)
def test_distinct_values_found_at_exact_index(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# ---------- Empty and single-element edge cases ----------

def test_empty_list_returns_minus_one():
    assert find_first_in_sorted([], 0) == -1


def test_empty_list_any_value_returns_minus_one():
    assert find_first_in_sorted([], 42) == -1


def test_single_element_found():
    assert find_first_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, -7, 0])
def test_single_element_not_found(x):
    assert find_first_in_sorted([7], x) == -1


# ---------- Two-element boundaries ----------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 1], 1, 0),
        ([1, 2], 1, 0),
        ([1, 2], 2, 1),
        ([1, 2], 0, -1),
        ([1, 2], 3, -1),
        ([1, 2], 1.5 if False else 2, 1),
    ],
)
def test_two_element_lists(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# ---------- Duplicates ----------

def test_duplicates_at_start_return_zero():
    assert find_first_in_sorted([7, 7, 7, 8, 9], 7) == 0


def test_duplicates_at_end_return_first_of_run():
    assert find_first_in_sorted([1, 2, 3, 9, 9, 9], 9) == 3


def test_single_occurrence_of_value_in_middle():
    assert find_first_in_sorted([1, 3, 5, 7, 9], 5) == 2


def test_all_elements_equal_returns_zero():
    assert find_first_in_sorted([4] * 10, 4) == 0


def test_all_elements_equal_value_absent_returns_minus_one():
    assert find_first_in_sorted([4] * 10, 5) == -1


def test_run_of_two_at_end_and_beginning_of_run_detected():
    assert find_first_in_sorted([1, 2, 2], 2) == 1


def test_run_only_in_second_half():
    arr = [0, 1, 2, 3, 6, 6, 6, 6]
    assert find_first_in_sorted(arr, 6) == 4


@pytest.mark.parametrize("run_len", [1, 2, 3, 4, 5, 8, 9, 16, 17])
@pytest.mark.parametrize("prefix_len", [0, 1, 2, 3, 7])
def test_run_of_value_at_various_positions(run_len, prefix_len):
    prefix = list(range(prefix_len))  # values 0..prefix_len-1
    v = 1000
    suffix = [2000, 2001]
    arr = prefix + [v] * run_len + suffix
    assert find_first_in_sorted(arr, v) == prefix_len


# ---------- Absent values ----------

@pytest.mark.parametrize("x", [0, 4, 8])
def test_value_between_or_outside_elements_not_found(x):
    assert find_first_in_sorted([1, 3, 5, 7], x) == -1


def test_value_below_minimum_not_found():
    assert find_first_in_sorted([10, 20, 30], 5) == -1


def test_value_above_maximum_not_found():
    assert find_first_in_sorted([10, 20, 30], 35) == -1


def test_value_between_duplicate_runs_not_found():
    assert find_first_in_sorted([2, 2, 4, 4], 3) == -1


def test_absent_value_in_duplicate_array():
    assert find_first_in_sorted([1] * 8, 2) == -1


# ---------- Negative numbers and zero ----------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([-5, -3, -3, 0, 2], -3, 1),
        ([-5, -3, -3, 0, 2], -5, 0),
        ([-5, -3, -3, 0, 2], 2, 4),
        ([-5, -3, -3, 0, 2], -6, -1),
        ([-5, -3, -3, 0, 2], 1, -1),
        ([-1, 0, 0, 1], 0, 1),
        ([-1, 0, 0, 1], -1, 0),
        ([-1, 0, 0, 1], 1, 3),
    ],
)
def test_negative_and_zero_values(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


def test_all_negative_list():
    assert find_first_in_sorted([-9, -9, -4, -1], -4) == 2


# ---------- Large integers ----------

def test_very_large_values():
    big = 10**12
    assert find_first_in_sorted([big, big + 1], big + 1) == 1
    assert find_first_in_sorted([big, big + 1], big) == 0
    assert find_first_in_sorted([big, big + 1], big - 1) == -1


# ---------- Power-of-two-ish lengths (binary search boundary bugs) ----------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_every_index_found_for_distinct_sorted_list(n):
    arr = list(range(n))
    for i in range(n):
        assert find_first_in_sorted(arr, i) == i


@pytest.mark.parametrize("n", [1, 2, 3, 7, 8, 9, 16, 17])
def test_all_equal_lengths_return_zero(n):
    assert find_first_in_sorted([5] * n, 5) == 0
    assert find_first_in_sorted([5] * n, 6) == -1


# ---------- Exhaustive small-case comparison against oracle ----------

def test_exhaustive_small_sorted_lists_match_reference():
    values = range(4)
    queries = range(-1, 5)
    for n in range(0, 7):
        for combo in itertools.combinations_with_replacement(values, n):
            arr = list(combo)
            for x in queries:
                assert find_first_in_sorted(arr, x) == reference(arr, x), (arr, x)


# ---------- Properties of the result ----------

@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 2, 2, 2, 3, 5, 5], 2),
        ([1, 2, 2, 2, 3, 5, 5], 5),
        ([0, 0, 0, 0], 0),
        ([-2, -1, -1, 4, 4, 4], 4),
    ],
)
def test_result_is_first_occurrence_property(arr, x):
    i = find_first_in_sorted(arr, x)
    assert i != -1
    assert arr[i] == x
    assert i == 0 or arr[i - 1] < x


def test_return_type_is_int():
    assert type(find_first_in_sorted([1, 2, 3], 2)) is int
    assert type(find_first_in_sorted([1, 2, 3], 9)) is int


def test_input_list_not_mutated():
    arr = [1, 3, 3, 3, 7, 9]
    snapshot = list(arr)
    find_first_in_sorted(arr, 3)
    find_first_in_sorted(arr, 8)
    assert arr == snapshot


def test_repeated_calls_are_consistent():
    arr = [1, 1, 2, 3, 3, 3]
    first = find_first_in_sorted(arr, 3)
    for _ in range(50):
        assert find_first_in_sorted(arr, 3) == first == 3


# ---------- Large input (performance and correctness at scale) ----------

@pytest.mark.parametrize("v", [0, 1, 500, 66666, 99999])
def test_large_list_first_occurrence(v):
    arr = [i // 3 for i in range(300_000)]
    assert find_first_in_sorted(arr, v) == 3 * v


def test_large_list_absent_value():
    arr = [i // 3 for i in range(300_000)]
    assert find_first_in_sorted(arr, 100_000) == -1
    assert find_first_in_sorted(arr, -1) == -1
