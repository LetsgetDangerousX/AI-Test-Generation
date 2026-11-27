import random

import pytest

from find_in_sorted import find_in_sorted


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_returns_3():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


# ---------------------------------------------------------------------------
# Exact values on hand-picked inputs (unique and small arrays)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr,x,expected",
    [
        ([], 0, -1),
        ([], 42, -1),
        ([0], 0, 0),
        ([7], 7, 0),
        ([7], 6, -1),
        ([7], 8, -1),
        ([1, 2], 1, 0),
        ([1, 2], 2, 1),
        ([1, 2], 3, -1),
        ([1, 2, 3], 2, 1),
        ([-5, -1, 0, 4], -5, 0),
        ([-5, -1, 0, 4], -1, 1),
        ([-5, -1, 0, 4], 0, 2),
        ([-5, -1, 0, 4], 4, 3),
        ([-5, -1, 0, 4], -6, -1),
        ([-5, -1, 0, 4], 1, -1),
        ([-5, -1, 0, 4], 5, -1),
        ([10**12, 10**15], 10**15, 1),
        ([10**12, 10**15], 10**12, 0),
        ([10**12, 10**15], 10**13, -1),
    ],
)
def test_exact_values(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


# ---------------------------------------------------------------------------
# Odd-length and even-length unique arrays: every position is found exactly
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("arr", [
    [1, 3, 5, 7, 9, 11, 13],
    [2, 4, 6, 8, 10, 12],
    [1, 2, 3, 4, 5],
    [-10, -3, 0, 8, 21, 55, 100, 101],
])
def test_every_element_found_at_its_index(arr):
    for i, value in enumerate(arr):
        assert find_in_sorted(arr, value) == i


@pytest.mark.parametrize("arr", [
    [1, 3, 5, 7, 9, 11, 13],
    [2, 4, 6, 8, 10, 12],
])
def test_values_between_and_outside_elements_not_found(arr):
    lo, hi = arr[0], arr[-1]
    assert find_in_sorted(arr, lo - 1) == -1
    assert find_in_sorted(arr, hi + 1) == -1
    for a, b in zip(arr, arr[1:]):
        assert find_in_sorted(arr, a + 1) == -1
        assert b - a > 1  # sanity: gaps exist in these fixtures


# ---------------------------------------------------------------------------
# Boundary values: min, max, just beyond min and max
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 15, 16, 17, 31, 32, 33])
def test_min_and_max_boundaries(n):
    arr = list(range(10, 10 + 3 * n, 3))
    assert find_in_sorted(arr, arr[0]) == 0
    assert find_in_sorted(arr, arr[-1]) == n - 1
    assert find_in_sorted(arr, arr[0] - 1) == -1
    assert find_in_sorted(arr, arr[-1] + 1) == -1


# ---------------------------------------------------------------------------
# Exhaustive check over many sizes: all positions found, all gaps missed
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", list(range(1, 65)))
def test_exhaustive_small_sizes(n):
    arr = [2 * i for i in range(n)]  # 0, 2, 4, ..., 2n-2
    for i in range(n):
        assert find_in_sorted(arr, 2 * i) == i
    for i in range(n):
        assert find_in_sorted(arr, 2 * i + 1) == -1
    assert find_in_sorted(arr, -1) == -1
    assert find_in_sorted(arr, 2 * n + 1) == -1


# ---------------------------------------------------------------------------
# Duplicates: result must be a valid index holding x; -1 only if absent
# ---------------------------------------------------------------------------

def test_duplicates_spec_array_returns_an_occurrence():
    arr = [3, 4, 5, 5, 5, 5, 6]
    result = find_in_sorted(arr, 5)
    assert result in {2, 3, 4, 5}
    assert arr[result] == 5


@pytest.mark.parametrize("x,allowed", [
    (1, {0}),
    (2, {1, 2, 3}),
    (3, {4}),
])
def test_duplicates_small_array(x, allowed):
    arr = [1, 2, 2, 2, 3]
    result = find_in_sorted(arr, x)
    assert result in allowed
    assert arr[result] == x


@pytest.mark.parametrize("n", list(range(1, 30)))
def test_all_equal_values(n):
    arr = [5] * n
    result = find_in_sorted(arr, 5)
    assert 0 <= result < n
    assert arr[result] == 5
    assert find_in_sorted(arr, 4) == -1
    assert find_in_sorted(arr, 6) == -1


def test_duplicate_block_with_absent_value_between():
    arr = [1, 1, 1, 4, 4, 9, 9, 9]
    assert find_in_sorted(arr, 2) == -1
    assert find_in_sorted(arr, 5) == -1
    assert find_in_sorted(arr, 8) == -1
    r = find_in_sorted(arr, 4)
    assert r in {3, 4} and arr[r] == 4
    r = find_in_sorted(arr, 9)
    assert r in {5, 6, 7} and arr[r] == 9


# ---------------------------------------------------------------------------
# Property-style test with a fixed seed
# ---------------------------------------------------------------------------

def test_seeded_random_sorted_arrays_with_duplicates():
    rng = random.Random(12345)
    for _ in range(500):
        n = rng.randint(0, 30)
        arr = sorted(rng.randint(-20, 20) for _ in range(n))
        x = rng.randint(-25, 25)
        result = find_in_sorted(arr, x)
        if x in arr:
            assert isinstance(result, int)
            assert 0 <= result < len(arr)
            assert arr[result] == x
        else:
            assert result == -1


# ---------------------------------------------------------------------------
# Behavioral properties
# ---------------------------------------------------------------------------

def test_does_not_mutate_input():
    arr = [1, 3, 5, 7, 9]
    snapshot = list(arr)
    find_in_sorted(arr, 5)
    find_in_sorted(arr, 4)
    assert arr == snapshot


def test_returns_int_type():
    assert type(find_in_sorted([1, 2, 3], 2)) is int
    assert type(find_in_sorted([1, 2, 3], 9)) is int


def test_empty_list_always_minus_one():
    for x in (-1, 0, 1, 10**18):
        assert find_in_sorted([], x) == -1


def test_large_sorted_list_exact_indices():
    n = 200_000
    arr = [2 * i for i in range(n)]
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 2 * (n - 1)) == n - 1
    assert find_in_sorted(arr, 2 * (n // 2)) == n // 2
    assert find_in_sorted(arr, 2 * 123457) == 123457
    assert find_in_sorted(arr, 2 * 123457 + 1) == -1
    assert find_in_sorted(arr, -2) == -1
    assert find_in_sorted(arr, 2 * n) == -1
