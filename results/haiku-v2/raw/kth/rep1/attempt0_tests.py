import random

import pytest

from kth import kth


# ---------- Basic exact-value cases ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([5], 0, 5),
        ([1, 2], 0, 1),
        ([1, 2], 1, 2),
        ([2, 1], 0, 1),
        ([2, 1], 1, 2),
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
        ([10, 20, 30, 40, 50], 0, 10),
        ([10, 20, 30, 40, 50], 2, 30),
        ([10, 20, 30, 40, 50], 4, 50),
        ([4, 2, 5, 1, 3], 0, 1),
        ([4, 2, 5, 1, 3], 1, 2),
        ([4, 2, 5, 1, 3], 2, 3),
        ([4, 2, 5, 1, 3], 3, 4),
        ([4, 2, 5, 1, 3], 4, 5),
    ],
)
def test_exact_values_small_lists(arr, k, expected):
    assert kth(arr, k) == expected


# ---------- Pivot is first element: position of pivot matters ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([1, 9, 8, 7, 6], 0, 1),
        ([1, 9, 8, 7, 6], 1, 6),
        ([1, 9, 8, 7, 6], 4, 9),
        ([9, 1, 8, 7, 6], 0, 1),
        ([9, 1, 8, 7, 6], 4, 9),
        ([5, 5, 1, 9, 3], 0, 1),
        ([5, 5, 1, 9, 3], 1, 3),
        ([5, 5, 1, 9, 3], 2, 5),
        ([5, 5, 1, 9, 3], 3, 5),
        ([5, 5, 1, 9, 3], 4, 9),
    ],
)
def test_pivot_position_variants(arr, k, expected):
    assert kth(arr, k) == expected


# ---------- Duplicates ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([7, 7, 7], 0, 7),
        ([7, 7, 7], 1, 7),
        ([7, 7, 7], 2, 7),
        ([2, 1, 2, 1, 2], 0, 1),
        ([2, 1, 2, 1, 2], 1, 1),
        ([2, 1, 2, 1, 2], 2, 2),
        ([2, 1, 2, 1, 2], 3, 2),
        ([2, 1, 2, 1, 2], 4, 2),
        ([3, 3, 1, 1, 2, 2], 0, 1),
        ([3, 3, 1, 1, 2, 2], 1, 1),
        ([3, 3, 1, 1, 2, 2], 2, 2),
        ([3, 3, 1, 1, 2, 2], 3, 2),
        ([3, 3, 1, 1, 2, 2], 4, 3),
        ([3, 3, 1, 1, 2, 2], 5, 3),
        ([0, 0, 0, 5, 0], 3, 0),
        ([0, 0, 0, 5, 0], 4, 5),
    ],
)
def test_duplicates(arr, k, expected):
    assert kth(arr, k) == expected


# ---------- Negatives and zero ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([-1], 0, -1),
        ([-3, -1, -2], 0, -3),
        ([-3, -1, -2], 1, -2),
        ([-3, -1, -2], 2, -1),
        ([0, -1, 1], 0, -1),
        ([0, -1, 1], 1, 0),
        ([0, -1, 1], 2, 1),
        ([-5, 0, 5, -10, 10], 0, -10),
        ([-5, 0, 5, -10, 10], 2, 0),
        ([-5, 0, 5, -10, 10], 4, 10),
    ],
)
def test_negatives_and_zero(arr, k, expected):
    assert kth(arr, k) == expected


# ---------- Boundary values of k ----------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 50])
def test_k_zero_returns_minimum_for_reversed_input(n):
    arr = list(range(n, 0, -1))
    assert kth(arr, 0) == 1


@pytest.mark.parametrize("n", [1, 2, 3, 10, 50])
def test_k_last_returns_maximum_for_reversed_input(n):
    arr = list(range(n, 0, -1))
    assert kth(arr, n - 1) == n


@pytest.mark.parametrize("n", [1, 2, 3, 10, 50])
def test_k_last_returns_maximum_for_sorted_input(n):
    arr = list(range(n))
    assert kth(arr, n - 1) == n - 1


@pytest.mark.parametrize("n", [1, 2, 3, 10, 50])
def test_k_zero_returns_minimum_for_sorted_input(n):
    arr = list(range(n))
    assert kth(arr, 0) == 0


def test_single_element_only_valid_k_is_zero():
    assert kth([42], 0) == 42


# ---------- Sorted and reverse-sorted inputs, every k ----------

@pytest.mark.parametrize("n", [2, 5, 9, 20])
def test_sorted_input_every_k(n):
    arr = list(range(n))
    for k in range(n):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [2, 5, 9, 20])
def test_reverse_sorted_input_every_k(n):
    arr = list(range(n, 0, -1))
    for k in range(n):
        assert kth(arr, k) == k + 1


# ---------- All-equal and near-equal values ----------

@pytest.mark.parametrize("n", [1, 2, 5, 30])
def test_all_equal_every_k(n):
    arr = [4] * n
    for k in range(n):
        assert kth(arr, k) == 4


def test_two_values_many_copies():
    arr = [1] * 5 + [2] * 5
    for k in range(5):
        assert kth(arr, k) == 1
    for k in range(5, 10):
        assert kth(arr, k) == 2


# ---------- Input list is not mutated ----------

def test_does_not_mutate_input():
    arr = [5, 3, 8, 1, 9, 2]
    snapshot = list(arr)
    kth(arr, 3)
    assert arr == snapshot


def test_does_not_mutate_input_with_duplicates():
    arr = [2, 2, 1, 2, 3]
    snapshot = list(arr)
    kth(arr, 2)
    assert arr == snapshot


# ---------- Large values and magnitude ----------

def test_large_magnitude_values():
    arr = [10**18, -(10**18), 0, 10**9, -(10**9)]
    expected = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == expected[k]


# ---------- Equivalence with sorted(arr)[k] on seeded random inputs ----------

@pytest.mark.parametrize("seed", range(25))
def test_matches_sorted_on_seeded_random_lists(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 60)
    arr = [rng.randint(-20, 20) for _ in range(n)]
    expected = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == expected[k], f"arr={arr}, k={k}"


@pytest.mark.parametrize("seed", range(10))
def test_matches_sorted_on_seeded_distinct_lists(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(1, 80)
    arr = rng.sample(range(-500, 500), n)
    expected = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == expected[k]


def test_matches_sorted_on_larger_seeded_list():
    rng = random.Random(12345)
    arr = [rng.randint(0, 1000) for _ in range(300)]
    expected = sorted(arr)
    for k in (0, 1, 75, 149, 150, 225, 298, 299):
        assert kth(arr, k) == expected[k]


# ---------- Result is always an element of the input ----------

@pytest.mark.parametrize("seed", range(5))
def test_result_is_member_of_input(seed):
    rng = random.Random(777 + seed)
    arr = [rng.randint(-50, 50) for _ in range(40)]
    for k in range(len(arr)):
        assert kth(arr, k) in arr


# ---------- Rank property: exactly the right number of elements below/above ----------

@pytest.mark.parametrize("seed", range(8))
def test_rank_property(seed):
    rng = random.Random(4242 + seed)
    n = rng.randint(1, 50)
    arr = [rng.randint(0, 15) for _ in range(n)]
    for k in range(n):
        v = kth(arr, k)
        less = sum(1 for x in arr if x < v)
        less_or_eq = sum(1 for x in arr if x <= v)
        assert less <= k < less_or_eq, f"arr={arr}, k={k}, v={v}"
