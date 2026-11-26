import random

import pytest

from kth import kth


# ---------------------------------------------------------------------------
# Hand-picked cases with exact expected values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([5], 0, 5),
        ([0], 0, 0),
        ([-1], 0, -1),
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
        ([1, 2, 3, 4, 5], 0, 1),
        ([1, 2, 3, 4, 5], 2, 3),
        ([1, 2, 3, 4, 5], 4, 5),
        ([5, 4, 3, 2, 1], 0, 1),
        ([5, 4, 3, 2, 1], 4, 5),
        ([2, 1], 0, 1),
        ([2, 1], 1, 2),
        ([10, -10], 0, -10),
        ([10, -10], 1, 10),
        ([-5, 0, -1, 7], 0, -5),
        ([-5, 0, -1, 7], 1, -1),
        ([-5, 0, -1, 7], 2, 0),
        ([-5, 0, -1, 7], 3, 7),
        ([2, 2, 2], 0, 2),
        ([2, 2, 2], 1, 2),
        ([2, 2, 2], 2, 2),
        ([4, 4, 4, 4], 3, 4),
        ([1, 1, 2, 2, 3, 3], 0, 1),
        ([1, 1, 2, 2, 3, 3], 2, 2),
        ([1, 1, 2, 2, 3, 3], 5, 3),
        ([7, 3, 7, 3, 7], 0, 3),
        ([7, 3, 7, 3, 7], 1, 3),
        ([7, 3, 7, 3, 7], 2, 7),
        ([7, 3, 7, 3, 7], 4, 7),
        ([0, 0, 0, 1], 2, 0),
        ([0, 0, 0, 1], 3, 1),
        ([9, 8, 9, 8, 1, 1], 2, 8),
        ([10**18, -(10**18), 0], 0, -(10**18)),
        ([10**18, -(10**18), 0], 2, 10**18),
    ],
)
def test_explicit_cases(arr, k, expected):
    assert kth(arr, k) == expected


# ---------------------------------------------------------------------------
# Every k against the sorted() oracle, for fixed lists
# ---------------------------------------------------------------------------

FIXED_LISTS = [
    [1],
    [2, 1],
    [1, 2],
    [3, 3, 1, 1, 2, 2],
    [5, -3, 0, 5, -3, 9, 0],
    [0, 1, 2, 3, 4, 5, 6, 7],
    [7, 6, 5, 4, 3, 2, 1, 0],
    [4, 4, 4, 4, 4],
    [-2, -8, -1, -8, 0],
]


@pytest.mark.parametrize("arr", FIXED_LISTS)
def test_matches_sorted_for_every_k(arr):
    expected = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected[k], f"mismatch at k={k}"


# ---------------------------------------------------------------------------
# Permutations of range(n): kth(p, k) must equal k exactly
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 25])
def test_permutation_of_range_returns_index_value(n):
    rng = random.Random(1234 + n)
    perm = list(range(n))
    rng.shuffle(perm)
    for k in range(n):
        assert kth(perm, k) == k


# ---------------------------------------------------------------------------
# Seeded random tests against the oracle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(40))
def test_random_small_lists_match_oracle(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 25)
    arr = [rng.randint(-20, 20) for _ in range(n)]
    expected = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == expected[k]


@pytest.mark.parametrize("seed", range(10))
def test_random_wide_value_range_match_oracle(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(1, 40)
    arr = [rng.randint(-10**9, 10**9) for _ in range(n)]
    expected = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == expected[k]


@pytest.mark.parametrize("seed", range(10))
def test_random_heavy_duplicates_match_oracle(seed):
    rng = random.Random(2000 + seed)
    n = rng.randint(1, 40)
    arr = [rng.randint(0, 2) for _ in range(n)]
    expected = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == expected[k]


# ---------------------------------------------------------------------------
# Larger inputs (bounded to keep recursion depth and runtime small)
# ---------------------------------------------------------------------------

def test_sorted_ascending_large_samples():
    n = 200
    arr = list(range(n))
    for k in (0, 1, n // 2, n - 2, n - 1):
        assert kth(arr, k) == k


def test_sorted_descending_large_samples():
    n = 200
    arr = list(range(n, 0, -1))
    for k in (0, 1, n // 2, n - 1):
        assert kth(arr, k) == k + 1


def test_large_seeded_random_sample():
    rng = random.Random(777)
    arr = [rng.randint(-1000, 1000) for _ in range(300)]
    expected = sorted(arr)
    for k in (0, 1, 75, 150, 299):
        assert kth(arr, k) == expected[k]


def test_all_equal_large_every_index_returns_value():
    arr = [42] * 150
    for k in (0, 1, 74, 148, 149):
        assert kth(arr, k) == 42


# ---------------------------------------------------------------------------
# Structural / behavioural properties
# ---------------------------------------------------------------------------

def test_input_list_not_mutated():
    arr = [9, 4, 7, 1, 8, 2]
    snapshot = list(arr)
    for k in range(len(arr)):
        kth(arr, k)
    assert arr == snapshot


def test_result_is_an_element_of_input():
    rng = random.Random(55)
    arr = [rng.randint(-50, 50) for _ in range(30)]
    for k in range(len(arr)):
        assert kth(arr, k) in arr


def test_result_is_int_for_int_input():
    result = kth([3, 1, 2], 1)
    assert isinstance(result, int)
    assert result == 2


def test_minimum_and_maximum_are_found_at_boundaries():
    arr = [12, -7, 30, 4, -7, 22]
    assert kth(arr, 0) == min(arr) == -7
    assert kth(arr, len(arr) - 1) == max(arr) == 30


def test_pivot_is_first_element_not_special_when_first_is_min():
    arr = [1, 9, 8, 7, 6]
    assert kth(arr, 0) == 1
    assert kth(arr, 4) == 9


def test_pivot_is_first_element_not_special_when_first_is_max():
    arr = [9, 1, 8, 2, 7]
    assert kth(arr, 0) == 1
    assert kth(arr, 4) == 9


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


def test_k_equal_to_length_raises_index_error():
    # Precondition violated (k must be < len(arr)); this input drives the
    # recursion into an empty sublist, which raises IndexError.
    with pytest.raises(IndexError):
        kth([3, 1, 2], 3)
