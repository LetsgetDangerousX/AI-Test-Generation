import random
from collections import Counter

import pytest

from mergesort import mergesort


# ---------- Known inputs with exact expected outputs ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([0], [0]),
        ([5], [5]),
        ([-7], [-7]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([3, 1, 2], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 2], [2, 2]),
        ([1, 1, 1, 1], [1, 1, 1, 1]),
        ([4, 1, 3, 1, 2], [1, 1, 2, 3, 4]),
        ([5, 4, 3, 2, 1, 0], [0, 1, 2, 3, 4, 5]),
        ([0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5]),
        ([-1, -5, 3, 0, -2], [-5, -2, -1, 0, 3]),
        ([10, -10], [-10, 10]),
        ([7, 3, 7, 3], [3, 3, 7, 7]),
        ([0, 0, 0, -1, -1], [-1, -1, 0, 0, 0]),
        ([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], list(range(10))),
    ],
)
def test_known_inputs(arr, expected):
    assert mergesort(arr) == expected


# ---------- Merge boundary: left run exhausted first vs right run exhausted first ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3, 10], [1, 2, 3, 10]),    # left half exhausted, right leftover
        ([5, 6, 1, 2], [1, 2, 5, 6]),      # right half exhausted, left leftover
        ([1, 3, 0, 2], [0, 1, 2, 3]),
        ([4, 5, 6, 0], [0, 4, 5, 6]),
        ([0, 9, 8, 9], [0, 8, 9, 9]),
        ([2, 4, 1, 3, 5], [1, 2, 3, 4, 5]),
    ],
)
def test_merge_leftover_handling(arr, expected):
    assert mergesort(arr) == expected


# ---------- Boundary values around sizes and integer extremes ----------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65])
def test_reverse_sorted_various_lengths(n):
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 9, 16, 17, 33])
def test_sorted_input_various_lengths_unchanged(n):
    arr = list(range(n))
    assert mergesort(arr) == arr


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2**31, -(2**31), 0], [-(2**31), 0, 2**31]),
        ([10**18, -10**18, 1], [-10**18, 1, 10**18]),
        ([0, -1, 1], [-1, 0, 1]),
        ([-3, -3, -3], [-3, -3, -3]),
    ],
)
def test_integer_extremes(arr, expected):
    assert mergesort(arr) == expected


# ---------- Seeded randomized comparison against the built-in sorted ----------

@pytest.mark.parametrize("seed", range(25))
def test_random_lists_match_sorted(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 200)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", range(10))
def test_heavy_duplicates_match_sorted(seed):
    rng = random.Random(1000 + seed)
    arr = [rng.randint(0, 3) for _ in range(100)]
    result = mergesort(arr)
    assert result == sorted(arr)
    assert Counter(result) == Counter(arr)


@pytest.mark.parametrize("seed", range(5))
def test_output_is_permutation_of_input(seed):
    rng = random.Random(2000 + seed)
    arr = [rng.randint(-50, 50) for _ in range(60)]
    result = mergesort(arr)
    assert len(result) == len(arr)
    assert Counter(result) == Counter(arr)


def test_output_is_nondecreasing():
    rng = random.Random(4242)
    arr = [rng.randint(-100, 100) for _ in range(300)]
    result = mergesort(arr)
    assert all(a <= b for a, b in zip(result, result[1:]))


def test_sorting_is_idempotent():
    rng = random.Random(777)
    arr = [rng.randint(0, 20) for _ in range(50)]
    once = mergesort(arr)
    assert mergesort(once) == once


# ---------- Larger input (still fast) ----------

def test_large_sorted_and_reversed_inputs():
    n = 5000
    assert mergesort(list(range(n))) == list(range(n))
    assert mergesort(list(range(n, 0, -1))) == list(range(1, n + 1))


def test_large_seeded_random_input():
    rng = random.Random(99)
    arr = [rng.randint(-10**6, 10**6) for _ in range(5000)]
    assert mergesort(arr) == sorted(arr)


# ---------- Side effects and return-value properties ----------

@pytest.mark.parametrize("arr", [[3, 1, 2], [], [1], [5, 4, 3, 2, 1], [2, 2, 1, 1]])
def test_input_not_mutated(arr):
    original = list(arr)
    mergesort(arr)
    assert arr == original


def test_result_is_independent_of_input():
    arr = [3, 1, 2]
    result = mergesort(arr)
    result.append(99)
    assert arr == [3, 1, 2]


@pytest.mark.parametrize("arr", [[], [1], [3, 1, 2], [4, 4, 1, 0]])
def test_returns_list_type(arr):
    assert isinstance(mergesort(arr), list)


# ---------- Error conditions ----------

@pytest.mark.parametrize("bad", [None, 5, 3.5])
def test_non_sequence_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        mergesort(bad)


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        mergesort([1, "a"])
