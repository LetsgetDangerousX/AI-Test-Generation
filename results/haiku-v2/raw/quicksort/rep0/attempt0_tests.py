import random
from collections import Counter

import pytest

from quicksort import quicksort


# ---------------------------------------------------------------------------
# Fixed examples: normal cases, edge cases, and boundary values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([0], [0]),
        ([7], [7]),
        ([-7], [-7]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([3, 1, 2], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([5, 5], [5, 5]),
        ([5, 5, 5, 5], [5, 5, 5, 5]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([0, 0, 0, 1, -1], [-1, 0, 0, 0, 1]),
        ([1, -1], [-1, 1]),
        ([-3, -1, -2], [-3, -2, -1]),
        ([-1, 0, 1], [-1, 0, 1]),
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], list(range(1, 11))),
        (list(range(1, 11)), list(range(1, 11))),
        ([4, 2, 4, 2, 4, 2], [2, 2, 2, 4, 4, 4]),
        ([3, 3, 1, 3, 2, 3], [1, 2, 3, 3, 3, 3]),
        ([10**18, -10**18, 0], [-10**18, 0, 10**18]),
        ([2**63, -(2**63), 2**63 - 1], [-(2**63), 2**63 - 1, 2**63]),
    ],
)
def test_sorts_fixed_examples(arr, expected):
    assert quicksort(arr) == expected


# ---------------------------------------------------------------------------
# Pivot placement: the first element is the pivot, so test min, max,
# median, and repeated-pivot positions explicitly.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 5, 3, 9, 7], [1, 3, 5, 7, 9]),      # first is min
        ([9, 5, 3, 1, 7], [1, 3, 5, 7, 9]),      # first is max
        ([5, 9, 1, 7, 3], [1, 3, 5, 7, 9]),      # first is median
        ([4, 4, 1, 9, 4], [1, 4, 4, 4, 9]),      # pivot duplicated
        ([0, -1, 1, -1, 0], [-1, -1, 0, 0, 1]),  # pivot zero, negatives
        ([-2, 2, -2, 2], [-2, -2, 2, 2]),        # negative pivot duplicated
        ([1, 0], [0, 1]),
        ([0, 1], [0, 1]),
    ],
)
def test_pivot_position_cases(arr, expected):
    assert quicksort(arr) == expected


# ---------------------------------------------------------------------------
# Structured inputs at larger sizes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [100, 300, 500])
def test_already_sorted_large(n):
    arr = list(range(n))
    assert quicksort(arr) == arr


@pytest.mark.parametrize("n", [100, 300, 500])
def test_reverse_sorted_large(n):
    arr = list(range(n, 0, -1))
    assert quicksort(arr) == list(range(1, n + 1))


@pytest.mark.parametrize("n", [1, 2, 50, 300])
def test_all_equal_large(n):
    arr = [42] * n
    assert quicksort(arr) == [42] * n


@pytest.mark.parametrize("n", [50, 300])
def test_two_distinct_values_large(n):
    arr = [(i % 2) * 7 - 3 for i in range(n)]
    expected = sorted(arr)
    assert quicksort(arr) == expected


# ---------------------------------------------------------------------------
# Randomized comparison against the built-in sorted(), with fixed seeds
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(25))
@pytest.mark.parametrize("size", [1, 2, 5, 10, 50, 200])
def test_matches_builtin_sorted_small_range(seed, size):
    rng = random.Random(seed * 1000 + size)
    arr = [rng.randint(-50, 50) for _ in range(size)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", range(10))
@pytest.mark.parametrize("size", [10, 100])
def test_matches_builtin_sorted_wide_range(seed, size):
    rng = random.Random(seed + 7919 * size)
    arr = [rng.randint(-(10**9), 10**9) for _ in range(size)]
    assert quicksort(arr) == sorted(arr)


# ---------------------------------------------------------------------------
# Properties of the output
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(10))
def test_output_is_nondecreasing(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(80)]
    result = quicksort(arr)
    assert all(a <= b for a, b in zip(result, result[1:]))


@pytest.mark.parametrize("seed", range(10))
def test_output_is_permutation_of_input(seed):
    rng = random.Random(seed + 100)
    arr = [rng.randint(-5, 5) for _ in range(60)]
    result = quicksort(arr)
    assert len(result) == len(arr)
    assert Counter(result) == Counter(arr)


@pytest.mark.parametrize("seed", range(10))
def test_sorting_is_idempotent(seed):
    rng = random.Random(seed + 200)
    arr = [rng.randint(-30, 30) for _ in range(70)]
    once = quicksort(arr)
    assert quicksort(once) == once


def test_duplicates_are_preserved_not_dropped():
    arr = [2, 2, 2, 1, 1, 3, 3, 3, 3]
    result = quicksort(arr)
    assert result == [1, 1, 2, 2, 2, 3, 3, 3, 3]
    assert len(result) == len(arr)


# ---------------------------------------------------------------------------
# Input handling: no mutation, new list returned
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [5, 2, 9, 1, 5, 6],
        [3, 2, 1],
        [1, 2, 3],
        [7, 7, 7],
        [-1, 0, 1, -1],
    ],
)
def test_input_list_is_not_mutated(arr):
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot


@pytest.mark.parametrize("arr", [[3, 1, 2], [1, 2], [2, 1, 2, 1]])
def test_returns_new_list_object(arr):
    result = quicksort(arr)
    assert result is not arr
    assert isinstance(result, list)


def test_returned_list_is_independent_of_input():
    arr = [3, 1, 2]
    result = quicksort(arr)
    result.append(99)
    assert arr == [3, 1, 2]


def test_empty_input_returns_empty_list():
    result = quicksort([])
    assert result == []
    assert isinstance(result, list)


def test_tuple_input_returns_sorted_list():
    result = quicksort((3, 1, 2))
    assert result == [1, 2, 3]
    assert isinstance(result, list)


def test_empty_tuple_returns_empty_list():
    assert quicksort(()) == []


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [1, "a"],
        ["a", 1],
        [1, 2, "3"],
        [2, 1, None],
    ],
)
def test_mixed_incomparable_types_raise_type_error(arr):
    with pytest.raises(TypeError):
        quicksort(arr)


def test_error_does_not_mutate_input():
    arr = [1, "a", 2]
    snapshot = list(arr)
    with pytest.raises(TypeError):
        quicksort(arr)
    assert arr == snapshot


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(5))
def test_repeated_calls_give_same_result(seed):
    rng = random.Random(seed + 555)
    arr = [rng.randint(-100, 100) for _ in range(120)]
    assert quicksort(arr) == quicksort(arr)
