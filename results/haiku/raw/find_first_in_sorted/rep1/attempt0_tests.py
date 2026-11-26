import bisect
import random

import pytest

from find_first_in_sorted import find_first_in_sorted


def reference_first_index(arr, x):
    """Linear-scan oracle for the lowest index where arr[i] == x."""
    for i, v in enumerate(arr):
        if v == x:
            return i
    return -1


def bisect_reference(arr, x):
    """Independent oracle based on the standard library."""
    idx = bisect.bisect_left(arr, x)
    if idx < len(arr) and arr[idx] == x:
        return idx
    return -1


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_returns_first_of_duplicates():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


# ---------------------------------------------------------------------------
# Parametrized normal, edge, and boundary cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        # empty input
        ([], 5, -1),
        ([], 0, -1),
        # single element
        ([7], 7, 0),
        ([7], 3, -1),
        ([7], 9, -1),
        # distinct values, target at each boundary
        ([1, 2, 3, 4, 5], 1, 0),
        ([1, 2, 3, 4, 5], 5, 4),
        ([1, 2, 3, 4, 5], 3, 2),
        ([1, 2, 3, 4, 5], 2, 1),
        ([1, 2, 3, 4, 5], 4, 3),
        # target absent: below, above, and between elements
        ([1, 2, 3, 4, 5], 0, -1),
        ([1, 2, 3, 4, 5], 6, -1),
        ([1, 3, 5, 7], 4, -1),
        ([1, 3, 5, 7], 6, -1),
        ([1, 3, 5, 7], 2, -1),
        # all elements equal
        ([2, 2, 2, 2], 2, 0),
        ([0, 0, 0], 0, 0),
        ([5, 5], 5, 0),
        ([5, 5, 5, 5, 5, 5, 5], 5, 0),
        # duplicates at start, middle, end
        ([1, 1, 2, 2, 3, 3], 1, 0),
        ([1, 1, 2, 2, 3, 3], 2, 2),
        ([1, 1, 2, 2, 3, 3], 3, 4),
        ([1, 5, 5], 5, 1),
        ([1, 2, 5, 5], 5, 2),
        ([1, 5, 5, 5, 9], 5, 1),
        ([3, 4, 5, 5, 5, 5, 6], 3, 0),
        ([3, 4, 5, 5, 5, 5, 6], 6, 6),
        ([3, 4, 5, 5, 5, 5, 6], 4, 1),
        # negative numbers and zero
        ([-5, -3, -3, 0, 4], -3, 1),
        ([-5, -3, -3, 0, 4], -5, 0),
        ([-5, -3, -3, 0, 4], 0, 3),
        ([-5, -3, -3, 0, 4], -6, -1),
        ([-5, -3, -3, 0, 4], 5, -1),
        # large magnitude values
        ([10**9, 10**9, 10**12], 10**9, 0),
        ([10**9, 10**9, 10**12], 10**12, 2),
        ([-(10**12), 0, 10**12], -(10**12), 0),
    ],
)
def test_parametrized_cases(arr, x, expected):
    assert find_first_in_sorted(arr, x) == expected


# ---------------------------------------------------------------------------
# Must return the LOWEST index, not just any matching index
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_returns_lowest_index_for_run_of_duplicates(n):
    # Run of n copies of 9 placed after some smaller values.
    arr = [1, 2] + [9] * n + [10, 11]
    assert find_first_in_sorted(arr, 9) == 2


@pytest.mark.parametrize("run_len", [1, 2, 3, 4, 5, 8, 13])
def test_first_occurrence_when_run_starts_at_zero(run_len):
    arr = [4] * run_len + [8, 9, 10]
    assert find_first_in_sorted(arr, 4) == 0


@pytest.mark.parametrize("run_len", [1, 2, 3, 4, 5, 8, 13])
def test_first_occurrence_when_run_ends_at_last_index(run_len):
    arr = [1, 2, 3] + [7] * run_len
    assert find_first_in_sorted(arr, 7) == 3


# ---------------------------------------------------------------------------
# Exhaustive small-size checks against oracles
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", range(0, 13))
def test_every_length_every_position_matches_reference(n):
    # Strictly increasing list of even numbers: 0, 2, 4, ...
    arr = [2 * i for i in range(n)]
    for i in range(n):
        assert find_first_in_sorted(arr, arr[i]) == i
    # Values between and outside the list are absent.
    for x in range(-1, 2 * n + 1):
        if x % 2 == 0 and 0 <= x // 2 < n:
            continue
        assert find_first_in_sorted(arr, x) == -1


@pytest.mark.parametrize("n", range(1, 13))
def test_every_length_with_full_duplicate_runs(n):
    # Each value v appears (v % 3) + 1 times; check first occurrence of each.
    arr = []
    for v in range(n):
        arr.extend([v] * ((v % 3) + 1))
    for v in range(n):
        assert find_first_in_sorted(arr, v) == arr.index(v)
    assert find_first_in_sorted(arr, n) == -1
    assert find_first_in_sorted(arr, -1) == -1


def test_seeded_random_sorted_lists_match_linear_oracle():
    rng = random.Random(20240601)
    for _ in range(400):
        size = rng.randint(0, 40)
        arr = sorted(rng.randint(-10, 10) for _ in range(size))
        x = rng.randint(-12, 12)
        assert find_first_in_sorted(arr, x) == reference_first_index(arr, x)


def test_seeded_random_sorted_lists_match_bisect_oracle():
    rng = random.Random(777)
    for _ in range(200):
        size = rng.randint(0, 60)
        arr = sorted(rng.randint(0, 25) for _ in range(size))
        x = rng.randint(-2, 27)
        assert find_first_in_sorted(arr, x) == bisect_reference(arr, x)


# ---------------------------------------------------------------------------
# Larger inputs (must still be fast)
# ---------------------------------------------------------------------------

def test_large_list_single_run_in_middle():
    arr = list(range(50000)) + [70000] * 1000 + list(range(70001, 80000))
    arr.sort()
    expected = bisect_reference(arr, 70000)
    assert find_first_in_sorted(arr, 70000) == expected
    assert arr[expected] == 70000
    assert expected == 0 or arr[expected - 1] != 70000


def test_large_list_all_equal_returns_zero():
    arr = [42] * 100000
    assert find_first_in_sorted(arr, 42) == 0


def test_large_list_absent_value_returns_minus_one():
    arr = [2 * i for i in range(100000)]
    assert find_first_in_sorted(arr, 99999) == -1
    assert find_first_in_sorted(arr, -2) == -1
    assert find_first_in_sorted(arr, 200000) == -1


def test_large_list_first_and_last_elements():
    arr = list(range(100000))
    assert find_first_in_sorted(arr, 0) == 0
    assert find_first_in_sorted(arr, 99999) == 99999


# ---------------------------------------------------------------------------
# Behavioral properties
# ---------------------------------------------------------------------------

def test_does_not_mutate_input_list():
    arr = [1, 2, 2, 2, 3]
    snapshot = list(arr)
    find_first_in_sorted(arr, 2)
    assert arr == snapshot


def test_accepts_tuple_input():
    assert find_first_in_sorted((3, 4, 5, 5, 6), 5) == 2
    assert find_first_in_sorted((3, 4, 5, 5, 6), 7) == -1


def test_returns_int_type():
    result = find_first_in_sorted([1, 2, 3], 2)
    assert isinstance(result, int)
    assert not isinstance(result, bool)
    assert result == 1


def test_returns_minus_one_not_none_when_absent():
    assert find_first_in_sorted([1, 2, 3], 9) == -1


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


def test_non_sequence_input_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(5, 1)


def test_mismatched_target_type_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted([1, 2, 3], "2")
