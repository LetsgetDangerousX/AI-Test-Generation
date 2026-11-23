import random
import pytest
from mergesort import mergesort


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([2, 1], [1, 2]),
        ([1, 2], [1, 2]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([5, 1, 4, 2, 3], [1, 2, 3, 4, 5]),
        ([1, 1, 1], [1, 1, 1]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([-1, -5, 3, 0], [-5, -1, 0, 3]),
        ([0, -1], [-1, 0]),
        ([10**12, -10**12, 0], [-10**12, 0, 10**12]),
        ([4, 3, 2, 1, 0, -1, -2, -3], [-3, -2, -1, 0, 1, 2, 3, 4]),
        ([1, 3, 5, 2, 4, 6], [1, 2, 3, 4, 5, 6]),
        ([4, 5, 6, 1, 2, 3], [1, 2, 3, 4, 5, 6]),
        ([1, 2, 3, 4, 5, 6, 7, 8], [1, 2, 3, 4, 5, 6, 7, 8]),
        ([8, 7, 6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6, 7, 8]),
        ([3, 3, 1, 1, 2, 2], [1, 1, 2, 2, 3, 3]),
    ],
)
def test_sorted_output(arr, expected):
    assert mergesort(arr) == expected


def test_does_not_mutate_input_multi():
    arr = [3, 1, 2]
    mergesort(arr)
    assert arr == [3, 1, 2]


def test_returns_list():
    assert isinstance(mergesort([2, 1]), list)


def test_empty_returns_empty_list():
    assert mergesort([]) == []


@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 33])
def test_sizes_reversed(n):
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


@pytest.mark.parametrize("n", [2, 3, 4, 5, 7, 8, 9, 16, 17])
def test_sizes_sorted(n):
    arr = list(range(n))
    assert mergesort(arr) == list(range(n))


@pytest.mark.parametrize("seed", range(10))
def test_random_matches_sorted(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(rng.randint(0, 60))]
    assert mergesort(arr) == sorted(arr)


def test_preserves_multiset_with_duplicates():
    arr = [5, 5, 3, 3, 5, 1, 1, 3]
    res = mergesort(arr)
    assert res == [1, 1, 3, 3, 3, 5, 5, 5]
    assert len(res) == len(arr)


def test_left_remainder_only():
    assert mergesort([5, 6, 7, 1]) == [1, 5, 6, 7]


def test_right_remainder_only():
    assert mergesort([1, 7, 8, 9]) == [1, 7, 8, 9]


def test_large_input():
    arr = list(range(1000, 0, -1))
    assert mergesort(arr) == list(range(1, 1001))
