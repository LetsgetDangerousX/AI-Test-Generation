import itertools
import random

import pytest

from kth import kth


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def reference(arr, k):
    """Specification oracle: sorted(arr)[k]."""
    return sorted(arr)[k]


# ---------------------------------------------------------------------------
# Single and two element inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value", [0, 1, -1, 42, -999, 10**12])
def test_single_element_returns_that_element(value):
    assert kth([value], 0) == value


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([1, 2], 0, 1),
        ([1, 2], 1, 2),
        ([2, 1], 0, 1),
        ([2, 1], 1, 2),
        ([5, 5], 0, 5),
        ([5, 5], 1, 5),
        ([-3, 7], 0, -3),
        ([-3, 7], 1, 7),
    ],
)
def test_two_elements(arr, k, expected):
    assert kth(arr, k) == expected


# ---------------------------------------------------------------------------
# Hand-picked examples with exact expected values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
        ([9, -1, 4, 0, 4], 0, -1),
        ([9, -1, 4, 0, 4], 1, 0),
        ([9, -1, 4, 0, 4], 2, 4),
        ([9, -1, 4, 0, 4], 3, 4),
        ([9, -1, 4, 0, 4], 4, 9),
        ([5, 5, 5], 0, 5),
        ([5, 5, 5], 1, 5),
        ([5, 5, 5], 2, 5),
        ([2, 2, 1, 2, 3], 0, 1),
        ([2, 2, 1, 2, 3], 1, 2),
        ([2, 2, 1, 2, 3], 2, 2),
        ([2, 2, 1, 2, 3], 3, 2),
        ([2, 2, 1, 2, 3], 4, 3),
        ([10, 20, 30, 40, 50, 60, 70], 3, 40),
        ([70, 60, 50, 40, 30, 20, 10], 0, 10),
        ([70, 60, 50, 40, 30, 20, 10], 6, 70),
    ],
)
def test_known_examples(arr, k, expected):
    assert kth(arr, k) == expected


# ---------------------------------------------------------------------------
# Structured inputs: sorted, reversed, all-equal, negatives
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50, 200])
def test_sorted_ascending_all_k(n):
    arr = list(range(n))
    for k in range(n):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50, 200])
def test_sorted_descending_all_k(n):
    arr = list(range(n - 1, -1, -1))
    for k in range(n):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 7, 100])
def test_all_equal_values_all_k(n):
    arr = [4] * n
    for k in range(n):
        assert kth(arr, k) == 4


@pytest.mark.parametrize(
    "arr",
    [
        [-5, -1, -10, -3],
        [-1, -1, -2, -2, -3],
        [-100, 0, 100],
    ],
)
def test_negative_values_match_sorted(arr):
    for k in range(len(arr)):
        assert kth(arr, k) == reference(arr, k)


# ---------------------------------------------------------------------------
# Pivot position: first element as minimum, maximum, median
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [0, 5, 3, 9, 7, 1],    # first is minimum
        [9, 5, 3, 0, 7, 1],    # first is maximum
        [5, 0, 9, 3, 7, 1],    # first is median-ish
        [1, 1, 0, 1, 2, 1],    # first duplicated many times
        [2, 9, 2, 0, 2, 9],    # first value repeated
    ],
)
def test_first_element_position_variants(arr):
    for k in range(len(arr)):
        assert kth(arr, k) == reference(arr, k)


# ---------------------------------------------------------------------------
# Boundary values of k
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [8, 3, 6, 1, 9],
        [4, 4, 4, 1],
        [-2, 0, 2, -4, 6, 6],
        [100, 50],
    ],
)
def test_k_zero_is_minimum_and_k_last_is_maximum(arr):
    assert kth(arr, 0) == min(arr)
    assert kth(arr, len(arr) - 1) == max(arr)


# ---------------------------------------------------------------------------
# Exhaustive small inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_exhaustive_all_permutations_of_distinct_values(n):
    for perm in itertools.permutations(range(n)):
        arr = list(perm)
        expected = sorted(arr)
        for k in range(n):
            assert kth(arr, k) == expected[k], (arr, k)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_exhaustive_all_lists_over_three_values(n):
    # Covers every multiset-shaped arrangement with duplicates.
    for arr_tuple in itertools.product([0, 1, 2], repeat=n):
        arr = list(arr_tuple)
        expected = sorted(arr)
        for k in range(n):
            assert kth(arr, k) == expected[k], (arr, k)


# ---------------------------------------------------------------------------
# Randomized comparison against the spec, with a fixed seed
# ---------------------------------------------------------------------------

def test_random_small_arrays_match_sorted_fixed_seed():
    rng = random.Random(12345)
    for _ in range(300):
        n = rng.randint(1, 40)
        arr = [rng.randint(-20, 20) for _ in range(n)]
        k = rng.randrange(n)
        assert kth(arr, k) == reference(arr, k), (arr, k)


def test_random_medium_arrays_all_k_fixed_seed():
    rng = random.Random(987654)
    arr = [rng.randint(-1000, 1000) for _ in range(150)]
    expected = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected[k], k


def test_random_arrays_with_heavy_duplicates_fixed_seed():
    rng = random.Random(2024)
    for _ in range(100):
        n = rng.randint(1, 60)
        arr = [rng.randint(0, 3) for _ in range(n)]
        k = rng.randrange(n)
        assert kth(arr, k) == reference(arr, k), (arr, k)


def test_large_values_fixed_seed():
    rng = random.Random(77)
    arr = [rng.randint(-(10**15), 10**15) for _ in range(120)]
    expected = sorted(arr)
    for k in (0, 1, 59, 60, 118, 119):
        assert kth(arr, k) == expected[k]


# ---------------------------------------------------------------------------
# Result properties
# ---------------------------------------------------------------------------

def test_result_is_member_of_input():
    arr = [11, 4, 8, 15, 4, 23]
    for k in range(len(arr)):
        assert kth(arr, k) in arr


def test_result_is_int_type():
    assert type(kth([3, 1, 2], 1)) is int


def test_input_list_is_not_mutated():
    arr = [4, 2, 9, 1, 7, 2]
    original = list(arr)
    for k in range(len(arr)):
        kth(arr, k)
    assert arr == original


def test_input_is_not_reordered_when_result_checked():
    arr = [5, 3, 8, 1]
    kth(arr, 2)
    assert arr == [5, 3, 8, 1]


# ---------------------------------------------------------------------------
# Error conditions (precondition violations)
# ---------------------------------------------------------------------------

def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize(
    "arr, k",
    [
        ([1], 1),
        ([1, 2], 2),
        ([3, 1, 2], 3),
        ([3, 1, 2], 4),
        ([5, 5, 5], 3),
        ([9, 8, 7, 6], 10),
    ],
)
def test_k_at_or_beyond_length_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        kth(arr, k)
</br>
