import random
from collections import Counter

import pytest

from mergesort import mergesort


# ---------- Known small inputs ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([0], [0]),
        ([7], [7]),
        ([-3], [-3]),
        ([2, 1], [1, 2]),
        ([1, 2], [1, 2]),
        ([3, 1, 2], [1, 2, 3]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([5, 1, 4, 2, 3], [1, 2, 3, 4, 5]),
        ([4, 3, 2, 1], [1, 2, 3, 4]),
        ([0, -1, 1], [-1, 0, 1]),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], list(range(1, 11))),
        ([1, 4, 2, 3], [1, 2, 3, 4]),
        ([1, 2, 3, 0], [0, 1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
    ],
)
def test_known_inputs(arr, expected):
    assert mergesort(arr) == expected


# ---------- Duplicates ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 2], [2, 2]),
        ([3, 1, 3, 1], [1, 1, 3, 3]),
        ([5, 5, 5, 5, 5], [5, 5, 5, 5, 5]),
        ([1, 3, 2, 3, 1, 2], [1, 1, 2, 2, 3, 3]),
        ([0, 0, -1, -1], [-1, -1, 0, 0]),
        ([9, 8, 9, 8, 9], [8, 8, 9, 9, 9]),
        ([1, 1, 1, 0], [0, 1, 1, 1]),
        ([0, 1, 1, 1], [0, 1, 1, 1]),
    ],
)
def test_duplicates(arr, expected):
    assert mergesort(arr) == expected


# ---------- Negative numbers and large magnitudes ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-5, -10, 0, 10, 5], [-10, -5, 0, 5, 10]),
        ([-1, -2, -3], [-3, -2, -1]),
        ([10**18, -10**18, 0], [-10**18, 0, 10**18]),
        ([2**63, -2**63, 2**63 - 1], [-2**63, 2**63 - 1, 2**63]),
        ([0, -0, 0], [0, 0, 0]),
    ],
)
def test_negatives_and_large_values(arr, expected):
    assert mergesort(arr) == expected


# ---------- Sorted and reverse-sorted inputs at many sizes ----------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 9, 16, 17, 31, 32, 33])
def test_already_sorted_input(n):
    arr = list(range(n))
    assert mergesort(arr) == list(range(n))


@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 9, 16, 17, 31, 32, 33])
def test_reverse_sorted_input(n):
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


# ---------- Boundary sizes against the reference sorted() ----------

@pytest.mark.parametrize(
    "n", [0, 1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 64, 65, 100]
)
def test_matches_builtin_sorted_on_seeded_random_lists(n):
    rng = random.Random(1234 + n)
    arr = [rng.randint(-50, 50) for _ in range(n)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", range(25))
def test_matches_builtin_sorted_many_seeds(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 60)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    assert mergesort(arr) == sorted(arr)


# ---------- Uneven remainders after the merge loop ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        # left remainder is leftover after the loop
        ([1, 2, 3, 4, 5, 6, 0], [0, 1, 2, 3, 4, 5, 6]),
        # right remainder is leftover after the loop
        ([0, 4, 5, 6, 1, 2, 3], [0, 1, 2, 3, 4, 5, 6]),
        # all of one side is smaller
        ([9, 8, 1, 2], [1, 2, 8, 9]),
        ([1, 2, 8, 9, 0], [0, 1, 2, 8, 9]),
    ],
)
def test_uneven_merge_remainders(arr, expected):
    assert mergesort(arr) == expected


# ---------- Output properties ----------

@pytest.mark.parametrize("n", [0, 1, 2, 5, 10, 50])
def test_output_is_a_list(n):
    arr = list(range(n, 0, -1))
    assert isinstance(mergesort(arr), list)


@pytest.mark.parametrize("n", [2, 5, 10, 50, 200])
def test_output_is_permutation_of_input(n):
    rng = random.Random(42 + n)
    arr = [rng.randint(0, 9) for _ in range(n)]
    result = mergesort(arr)
    assert len(result) == n
    assert Counter(result) == Counter(arr)


@pytest.mark.parametrize("n", [2, 5, 10, 50, 200])
def test_output_is_non_decreasing(n):
    rng = random.Random(7 + n)
    arr = [rng.randint(-100, 100) for _ in range(n)]
    result = mergesort(arr)
    assert all(result[k] <= result[k + 1] for k in range(len(result) - 1))


# ---------- Input is not mutated ----------

@pytest.mark.parametrize(
    "arr",
    [
        [3, 1, 2],
        [5, 4, 3, 2, 1],
        [2, 2, 1, 1],
        [1],
        [],
    ],
)
def test_input_not_mutated(arr):
    original = list(arr)
    mergesort(arr)
    assert arr == original


def test_repeated_calls_are_consistent():
    arr = [4, 2, 9, 1, 7]
    first = mergesort(arr)
    second = mergesort(arr)
    assert first == second == [1, 2, 4, 7, 9]


# ---------- Larger input ----------

def test_large_seeded_input():
    rng = random.Random(2024)
    arr = [rng.randint(-10**6, 10**6) for _ in range(5000)]
    assert mergesort(arr) == sorted(arr)


def test_large_input_with_many_duplicates():
    rng = random.Random(99)
    arr = [rng.randint(0, 4) for _ in range(3000)]
    assert mergesort(arr) == sorted(arr)


# ---------- Error conditions ----------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        mergesort(None)


@pytest.mark.parametrize("value", [5, 0, -1])
def test_non_sequence_scalar_raises_type_error(value):
    with pytest.raises(TypeError):
        mergesort(value)


@pytest.mark.parametrize(
    "arr",
    [
        [1, "a"],
        ["b", 1],
        [1, None, 2],
        [3, 1, "x", 2],
    ],
)
def test_mixed_incomparable_types_raise_type_error(arr):
    with pytest.raises(TypeError):
        mergesort(arr)
