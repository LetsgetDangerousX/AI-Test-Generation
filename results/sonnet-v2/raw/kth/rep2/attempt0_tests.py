import random

import pytest

from kth import kth


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([7], 0, 7),
        ([1, 2], 0, 1),
        ([1, 2], 1, 2),
        ([2, 1], 0, 1),
        ([2, 1], 1, 2),
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
    ],
)
def test_small_lists(arr, k, expected):
    assert kth(arr, k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9])),
)
def test_every_index_of_shuffled_list(k, expected):
    assert kth([5, 9, 1, 7, 3, 8, 2, 6, 4], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([10, 20, 30, 40, 50])),
)
def test_every_index_of_sorted_list(k, expected):
    assert kth([10, 20, 30, 40, 50], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([10, 20, 30, 40, 50])),
)
def test_every_index_of_reverse_sorted_list(k, expected):
    assert kth([50, 40, 30, 20, 10], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([1, 1, 3, 3, 3, 5, 5])),
)
def test_duplicates_around_pivot(k, expected):
    assert kth([3, 5, 1, 3, 5, 1, 3], k) == expected


@pytest.mark.parametrize("k", [0, 1, 2, 3, 4])
def test_all_equal_elements(k):
    assert kth([4, 4, 4, 4, 4], k) == 4


@pytest.mark.parametrize(
    "k, expected",
    [(0, 2), (1, 2), (2, 2), (3, 9)],
)
def test_duplicate_pivot_is_minimum(k, expected):
    assert kth([2, 9, 2, 2], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    [(0, 1), (1, 8), (2, 8), (3, 8)],
)
def test_duplicate_pivot_is_maximum(k, expected):
    assert kth([8, 1, 8, 8], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([-10, -3, -1, 0, 2, 7])),
)
def test_negative_and_zero_values(k, expected):
    assert kth([0, -3, 7, -10, 2, -1], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    [(0, -(10**30)), (1, 0), (2, 10**30)],
)
def test_very_large_integers(k, expected):
    assert kth([10**30, -(10**30), 0], k) == expected


@pytest.mark.parametrize(
    "arr, k",
    [
        ([4, 2, 5, 1, 3], 0),
        ([4, 2, 5, 1, 3], 4),
        ([2, 2, 1, 3, 2], 2),
    ],
)
def test_input_is_not_mutated(arr, k):
    original = list(arr)
    kth(arr, k)
    assert arr == original


@pytest.mark.parametrize("k", [0, 1, 99, 100, 198, 199])
def test_moderately_long_sorted_list(k):
    assert kth(list(range(200)), k) == k


@pytest.mark.parametrize("seed", range(20))
def test_matches_sorted_on_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(rng.randint(1, 50))]
    expected = sorted(arr)
    assert [kth(arr, k) for k in range(len(arr))] == expected


def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize(
    "arr, k",
    [
        ([1], 1),
        ([1], -1),
        ([3, 1, 2], 3),
        ([3, 1, 2], 10),
        ([3, 1, 2], -1),
        ([5, 5, 5], 3),
    ],
)
def test_out_of_range_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        kth(arr, k)
