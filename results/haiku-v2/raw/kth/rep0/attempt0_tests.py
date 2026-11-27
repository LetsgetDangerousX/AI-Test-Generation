import random

import pytest

from kth import kth


# ---------- Basic known answers ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([7], 0, 7),
        ([1, 2], 0, 1),
        ([2, 1], 0, 1),
        ([2, 1], 1, 2),
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
        ([5, 3, 8, 1, 9, 2], 0, 1),
        ([5, 3, 8, 1, 9, 2], 2, 3),
        ([5, 3, 8, 1, 9, 2], 3, 5),
        ([5, 3, 8, 1, 9, 2], 5, 9),
    ],
)
def test_known_values(arr, k, expected):
    assert kth(arr, k) == expected


# ---------- Single element ----------

@pytest.mark.parametrize("value", [-1000, -1, 0, 1, 42, 10**9])
def test_single_element_returns_that_element(value):
    assert kth([value], 0) == value


# ---------- Boundary k values (min and max) ----------

@pytest.mark.parametrize(
    "arr",
    [
        [4, 2, 9, 7, 1],
        [10, -3, 0, 0, 8, -3],
        [1, 1, 1],
        [-5, -10, -1, -7],
        list(range(20, 0, -1)),
    ],
)
def test_min_and_max_boundaries(arr):
    s = sorted(arr)
    assert kth(arr, 0) == s[0]
    assert kth(arr, len(arr) - 1) == s[-1]


# ---------- Duplicates ----------

def test_all_equal_elements():
    arr = [6] * 10
    for k in range(len(arr)):
        assert kth(arr, k) == 6


def test_duplicate_pivot_value_median_position():
    # sorted: [1, 2, 3, 3, 3]
    arr = [3, 1, 3, 2, 3]
    assert kth(arr, 0) == 1
    assert kth(arr, 1) == 2
    assert kth(arr, 2) == 3
    assert kth(arr, 3) == 3
    assert kth(arr, 4) == 3


def test_duplicates_at_first_position():
    # pivot is arr[0] and is repeated
    arr = [5, 5, 1, 5, 9, 5]
    # sorted: [1, 5, 5, 5, 5, 9]
    expected = [1, 5, 5, 5, 5, 9]
    for k, exp in enumerate(expected):
        assert kth(arr, k) == exp


def test_two_distinct_values_many_copies():
    arr = [2, 1, 2, 1, 2, 1, 2]
    # sorted: [1,1,1,2,2,2,2]
    expected = [1, 1, 1, 2, 2, 2, 2]
    for k, exp in enumerate(expected):
        assert kth(arr, k) == exp


# ---------- Negative numbers and zero ----------

def test_negative_and_zero_values():
    arr = [0, -2, 5, -7, 3, 0, -2]
    # sorted: [-7, -2, -2, 0, 0, 3, 5]
    expected = [-7, -2, -2, 0, 0, 3, 5]
    for k, exp in enumerate(expected):
        assert kth(arr, k) == exp


def test_large_magnitude_values():
    arr = [10**12, -(10**12), 0, 10**9, -(10**9)]
    expected = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected[k]


# ---------- Ordered and reverse-ordered inputs ----------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 100, 300])
def test_sorted_ascending_input(n):
    arr = list(range(n))
    for k in (0, n // 2, n - 1):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 3, 10, 100, 300])
def test_sorted_descending_input(n):
    arr = list(range(n, 0, -1))
    for k in (0, n // 2, n - 1):
        assert kth(arr, k) == k + 1


# ---------- Exhaustive comparison with sorted() on small inputs ----------

def test_exhaustive_all_permutations_length_5():
    from itertools import permutations

    base = [1, 2, 3, 4, 5]
    for perm in permutations(base):
        arr = list(perm)
        expected = sorted(arr)
        for k in range(len(arr)):
            assert kth(arr, k) == expected[k], (arr, k)


def test_exhaustive_all_small_multisets_with_duplicates():
    from itertools import product

    for n in range(1, 5):
        for arr_t in product(range(3), repeat=n):
            arr = list(arr_t)
            expected = sorted(arr)
            for k in range(n):
                assert kth(arr, k) == expected[k], (arr, k)


# ---------- Randomized comparison with fixed seed ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_random_arrays_match_sorted_fixed_seed(seed):
    rng = random.Random(seed)
    for _ in range(40):
        n = rng.randint(1, 60)
        arr = [rng.randint(-50, 50) for _ in range(n)]
        expected = sorted(arr)
        k = rng.randrange(n)
        assert kth(arr, k) == expected[k], (arr, k)


@pytest.mark.parametrize("seed", [11, 12])
def test_random_arrays_all_ranks_fixed_seed(seed):
    rng = random.Random(seed)
    arr = [rng.randint(0, 1000) for _ in range(120)]
    expected = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected[k]


# ---------- Input is not mutated ----------

@pytest.mark.parametrize(
    "arr, k",
    [
        ([9, 4, 7, 1, 8], 2),
        ([3, 3, 3, 1], 0),
        ([-1, -5, 2], 1),
    ],
)
def test_input_list_not_mutated(arr, k):
    original = list(arr)
    kth(arr, k)
    assert arr == original


# ---------- Return value is an element of the input ----------

@pytest.mark.parametrize("seed", [21, 22, 23])
def test_result_is_member_of_input(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-100, 100) for _ in range(30)]
    for k in range(len(arr)):
        assert kth(arr, k) in arr


# ---------- Error conditions (outside precondition) ----------

def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize(
    "arr, k",
    [
        ([5], 1),
        ([5], -1),
        ([1, 2, 3], 3),
        ([1, 2, 3], 10),
        ([1, 2, 3], -1),
        ([4, 4, 4], 3),
    ],
)
def test_out_of_range_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        kth(arr, k)
