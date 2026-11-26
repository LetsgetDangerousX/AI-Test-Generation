import random
import sys
from collections import Counter

import pytest

from quicksort import quicksort


# ---------- Basic exact-value cases ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([0], [0]),
        ([7], [7]),
        ([-7], [-7]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([1, 1], [1, 1]),
        ([3, 1, 2], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 1, 3], [1, 2, 3]),
        ([5, 3, 8, 1, 9, 2], [1, 2, 3, 5, 8, 9]),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
        ([0, 0, 0], [0, 0, 0]),
        ([4, 4, 4, 4], [4, 4, 4, 4]),
    ],
)
def test_exact_expected_output(arr, expected):
    assert quicksort(arr) == expected


# ---------- Return type and identity ----------

def test_returns_a_list_for_nonempty_input():
    assert isinstance(quicksort([3, 1, 2]), list)


def test_returns_a_list_for_empty_input():
    result = quicksort([])
    assert isinstance(result, list)
    assert result == []


def test_empty_result_is_fresh_list():
    a = quicksort([])
    b = quicksort([])
    assert a == [] and b == []
    assert a is not b


def test_result_is_not_the_same_object_as_input():
    data = [2, 1, 3]
    result = quicksort(data)
    assert result is not data


def test_does_not_mutate_input():
    data = [5, 2, 9, 1, 5, 6]
    snapshot = list(data)
    quicksort(data)
    assert data == snapshot


def test_does_not_mutate_already_sorted_input():
    data = [1, 2, 3, 4]
    snapshot = list(data)
    quicksort(data)
    assert data == snapshot


# ---------- Ordering structure ----------

@pytest.mark.parametrize(
    "arr",
    [
        [9, 4, 7, 1, 1, 0, -3],
        list(range(50)),
        list(range(50, 0, -1)),
        [2, 2, 1, 1, 3, 3],
    ],
)
def test_output_is_nondecreasing(arr):
    result = quicksort(arr)
    for i in range(len(result) - 1):
        assert result[i] <= result[i + 1]


@pytest.mark.parametrize(
    "arr",
    [
        [3, 1, 2],
        [5, 5, 1],
        [1, 5, 5],
        [7, 0, 7, 0],
        [-1, -1, 2, 2],
    ],
)
def test_output_is_permutation_of_input(arr):
    result = quicksort(arr)
    assert Counter(result) == Counter(arr)
    assert len(result) == len(arr)


# ---------- Pivot-position edge cases (first element is pivot) ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 5, 3], [1, 3, 5]),          # pivot is minimum
        ([5, 1, 3], [1, 3, 5]),          # pivot is maximum
        ([3, 5, 1], [1, 3, 5]),          # pivot is middle value
        ([2, 1, 2], [1, 2, 2]),          # pivot duplicated later
        ([2, 2, 1], [1, 2, 2]),          # pivot duplicated, smaller after
        ([1, 1, 2], [1, 1, 2]),          # pivot duplicated at minimum
        ([0, -1, 1], [-1, 0, 1]),        # pivot zero, mixed signs
        ([-1, 0, 1], [-1, 0, 1]),        # pivot is negative minimum
        ([1, 0, -1], [-1, 0, 1]),        # pivot is positive maximum
    ],
)
def test_pivot_position_cases(arr, expected):
    assert quicksort(arr) == expected


# ---------- Duplicates ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 1, 2, 1, 2], [1, 1, 2, 2, 2]),
        ([5, 5, 5, 1, 5], [1, 5, 5, 5, 5]),
        ([3, 3, 1, 3, 2, 3], [1, 2, 3, 3, 3, 3]),
        ([0, 0, 0, -1, -1], [-1, -1, 0, 0, 0]),
    ],
)
def test_duplicates_are_preserved_exactly(arr, expected):
    result = quicksort(arr)
    assert result == expected
    assert result.count(2) == expected.count(2)


def test_all_equal_large_list():
    arr = [42] * 200
    assert quicksort(arr) == [42] * 200


# ---------- Negative numbers and zero ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-1, -2, -3], [-3, -2, -1]),
        ([-3, -1, -2], [-3, -2, -1]),
        ([0, -5, 5], [-5, 0, 5]),
        ([0], [0]),
        ([-0, 0], [0, 0]),
        ([100, -100, 0, -1, 1], [-100, -1, 0, 1, 100]),
    ],
)
def test_negative_and_zero_values(arr, expected):
    assert quicksort(arr) == expected


# ---------- Boundary integer values ----------

def test_extreme_integer_values():
    big = sys.maxsize
    small = -sys.maxsize - 1
    arr = [big, 0, small, big, small]
    assert quicksort(arr) == [small, small, 0, big, big]


def test_large_magnitude_integers():
    arr = [10**30, -(10**30), 10**18, -(10**18), 0]
    assert quicksort(arr) == [-(10**30), -(10**18), 0, 10**18, 10**30]


def test_adjacent_integers_ordering():
    arr = [1001, 1000, 1002, 999]
    assert quicksort(arr) == [999, 1000, 1001, 1002]


# ---------- Pre-sorted and reverse-sorted inputs ----------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 100, 300])
def test_already_sorted_input(n):
    arr = list(range(n))
    assert quicksort(arr) == arr


@pytest.mark.parametrize("n", [1, 2, 3, 10, 100, 300])
def test_reverse_sorted_input(n):
    arr = list(range(n, 0, -1))
    assert quicksort(arr) == list(range(1, n + 1))


# ---------- Idempotence and consistency ----------

def test_sorting_twice_is_idempotent():
    arr = [4, 2, 9, 2, 0, -7, 5]
    once = quicksort(arr)
    twice = quicksort(once)
    assert once == twice == [-7, 0, 2, 2, 4, 5, 9]


def test_sorting_sorted_output_returns_same_values():
    arr = [8, 3, 3, 1]
    assert quicksort(quicksort(arr)) == sorted(arr)


# ---------- Comparison with builtin sorted (seeded randomness) ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 5, 6, 7])
@pytest.mark.parametrize("size", [0, 1, 2, 5, 17, 64, 150])
def test_matches_builtin_sorted_random(seed, size):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(size)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [11, 22, 33])
def test_matches_builtin_sorted_wide_range(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-(10**9), 10**9) for _ in range(120)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [100, 101, 102])
def test_matches_builtin_sorted_heavy_duplicates(seed):
    rng = random.Random(seed)
    arr = [rng.randint(0, 3) for _ in range(200)]
    assert quicksort(arr) == sorted(arr)


def test_random_multiset_preserved():
    rng = random.Random(777)
    arr = [rng.randint(-5, 5) for _ in range(100)]
    result = quicksort(arr)
    assert Counter(result) == Counter(arr)
    assert result == sorted(arr)


# ---------- Stress-ish but bounded ----------

def test_moderate_size_list_sorted_correctly():
    rng = random.Random(2024)
    arr = [rng.randint(-1000, 1000) for _ in range(400)]
    assert quicksort(arr) == sorted(arr)
