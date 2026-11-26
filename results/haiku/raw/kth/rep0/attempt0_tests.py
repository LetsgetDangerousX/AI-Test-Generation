import itertools
import random

import pytest

from kth import kth


# ---------------------------------------------------------------------------
# Hand-picked exact-value cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
        ([5], 0, 5),
        ([2, 2, 2], 0, 2),
        ([2, 2, 2], 1, 2),
        ([2, 2, 2], 2, 2),
        ([1, 2, 2, 3], 0, 1),
        ([1, 2, 2, 3], 1, 2),
        ([1, 2, 2, 3], 2, 2),
        ([1, 2, 2, 3], 3, 3),
        ([-1, -5, 0, 3], 0, -5),
        ([-1, -5, 0, 3], 1, -1),
        ([-1, -5, 0, 3], 2, 0),
        ([-1, -5, 0, 3], 3, 3),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 0, 1),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 4, 5),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 9, 10),
        ([0, 0, 0, 1], 2, 0),
        ([0, 0, 0, 1], 3, 1),
        ([7, 7], 0, 7),
        ([7, 7], 1, 7),
        ([4, 1], 0, 1),
        ([4, 1], 1, 4),
    ],
)
def test_exact_values(arr, k, expected):
    assert kth(arr, k) == expected


# ---------------------------------------------------------------------------
# Boundary values of k
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("arr", [
    [1],
    [9, 4],
    [5, 3, 8],
    [-2, 7, 0, 7, 3],
    list(range(20)),
    list(range(20, 0, -1)),
])
def test_k_zero_is_minimum(arr):
    assert kth(arr, 0) == min(arr)


@pytest.mark.parametrize("arr", [
    [1],
    [9, 4],
    [5, 3, 8],
    [-2, 7, 0, 7, 3],
    list(range(20)),
    list(range(20, 0, -1)),
])
def test_k_last_is_maximum(arr):
    assert kth(arr, len(arr) - 1) == max(arr)


@pytest.mark.parametrize("pivot_value", [-100, 0, 1, 100])
def test_single_element_any_value(pivot_value):
    assert kth([pivot_value], 0) == pivot_value


# ---------------------------------------------------------------------------
# Pivot position interactions (first element is the pivot)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([1, 2, 3, 4, 5], 2, 3),   # first elem is minimum
        ([5, 1, 2, 3, 4], 2, 3),   # first elem is maximum
        ([3, 1, 5, 2, 4], 2, 3),   # first elem is median
        ([3, 3, 1, 3, 2], 2, 3),   # first elem duplicated
        ([3, 3, 1, 3, 2], 3, 3),
        ([3, 3, 1, 3, 2], 4, 3),
        ([3, 3, 1, 3, 2], 0, 1),
        ([3, 3, 1, 3, 2], 1, 2),
    ],
)
def test_pivot_position_cases(arr, k, expected):
    assert kth(arr, k) == expected


# ---------------------------------------------------------------------------
# Ordering patterns
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 50, 150])
def test_sorted_ascending_all_k(n):
    arr = list(range(n))
    for k in range(n):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 3, 10, 50, 150])
def test_sorted_descending_all_k(n):
    arr = list(range(n, 0, -1))
    for k in range(n):
        assert kth(arr, k) == k + 1


@pytest.mark.parametrize("n", [2, 5, 30])
def test_all_equal_all_k(n):
    arr = [42] * n
    for k in range(n):
        assert kth(arr, k) == 42


# ---------------------------------------------------------------------------
# Exhaustive comparison against sorted() for small inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("perm", list(itertools.permutations(range(5))))
def test_all_permutations_of_five_match_sorted(perm):
    arr = list(perm)
    expected_sorted = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected_sorted[k]


@pytest.mark.parametrize("arr", [
    [0, 0, 1, 1],
    [1, 0, 1, 0],
    [2, 0, 2, 0, 2],
    [-1, -1, -1, 0, 0, 1],
    [5, 5, 4, 4, 3, 3],
])
def test_duplicate_heavy_arrays_match_sorted(arr):
    expected_sorted = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected_sorted[k]


# ---------------------------------------------------------------------------
# Seeded randomized comparison against sorted()
# ---------------------------------------------------------------------------

def test_random_arrays_match_sorted_seeded():
    rng = random.Random(20240601)
    for _ in range(200):
        n = rng.randint(1, 60)
        arr = [rng.randint(-20, 20) for _ in range(n)]
        expected_sorted = sorted(arr)
        for k in range(n):
            assert kth(arr, k) == expected_sorted[k], (arr, k)


def test_random_distinct_large_arrays_match_sorted_seeded():
    rng = random.Random(777)
    arr = rng.sample(range(-10000, 10000), 300)
    expected_sorted = sorted(arr)
    for k in range(0, 300, 7):
        assert kth(arr, k) == expected_sorted[k], k


# ---------------------------------------------------------------------------
# Behavioral properties
# ---------------------------------------------------------------------------

def test_input_list_not_mutated():
    arr = [9, 2, 7, 4, 4, 1, 8]
    snapshot = list(arr)
    for k in range(len(arr)):
        kth(arr, k)
    assert arr == snapshot


def test_result_is_element_of_input():
    arr = [13, -4, 27, 8, 8, 0]
    for k in range(len(arr)):
        assert kth(arr, k) in arr


def test_returns_int_value_from_input():
    arr = [4, 10, -3, 6]
    result = kth(arr, 2)
    assert isinstance(result, int)
    assert result == 6


def test_does_not_depend_on_input_order_for_same_multiset():
    base = [5, 1, 4, 1, 3, 9, 2]
    expected = sorted(base)
    for perm in [base, list(reversed(base)), sorted(base), sorted(base, reverse=True)]:
        for k in range(len(base)):
            assert kth(perm, k) == expected[k]


# ---------------------------------------------------------------------------
# Error conditions (outside the precondition)
# ---------------------------------------------------------------------------

def test_empty_array_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize("arr, k", [
    ([1, 2, 3], 3),
    ([1, 2, 3], 10),
    ([1, 2], 2),
    ([7], 1),
])
def test_k_at_or_beyond_length_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        kth(arr, k)


@pytest.mark.parametrize("arr, k", [
    ([1, 2, 3], -1),
    ([5, 4], -2),
    ([9], -1),
])
def test_negative_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        kth(arr, k)
