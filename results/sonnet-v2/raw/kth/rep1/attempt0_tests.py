import itertools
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
def test_every_index_of_unsorted_list(k, expected):
    assert kth([5, 9, 1, 7, 3, 8, 2, 6, 4], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([10, 20, 30, 40, 50])),
)
def test_already_sorted_input(k, expected):
    assert kth([10, 20, 30, 40, 50], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([10, 20, 30, 40, 50])),
)
def test_reverse_sorted_input(k, expected):
    assert kth([50, 40, 30, 20, 10], k) == expected


@pytest.mark.parametrize("k", [0, 1, 2, 3, 4])
def test_all_equal_elements(k):
    assert kth([4, 4, 4, 4, 4], k) == 4


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([1, 1, 3, 3, 3, 5, 5])),
)
def test_duplicates_including_pivot(k, expected):
    assert kth([3, 5, 1, 3, 5, 1, 3], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([2, 2, 2, 8, 9, 9])),
)
def test_duplicates_away_from_pivot(k, expected):
    assert kth([8, 2, 9, 2, 9, 2], k) == expected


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
def test_very_large_magnitudes(k, expected):
    assert kth([10**30, -(10**30), 0], k) == expected


def test_result_is_value_not_index():
    assert kth([300, 100, 200], 1) == 200


@pytest.mark.parametrize("k", [0, 1, 2, 3])
def test_input_list_is_not_mutated(k):
    arr = [4, 2, 3, 1]
    kth(arr, k)
    assert arr == [4, 2, 3, 1]


@pytest.mark.parametrize("perm", list(itertools.permutations([1, 2, 3, 4, 5])))
def test_all_permutations_of_distinct_values(perm):
    arr = list(perm)
    assert [kth(arr, k) for k in range(5)] == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5])
def test_exhaustive_lists_with_duplicates(length):
    for values in itertools.product([0, 1, 2], repeat=length):
        arr = list(values)
        expected = sorted(arr)
        assert [kth(arr, k) for k in range(length)] == expected


@pytest.mark.parametrize("seed", range(10))
def test_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(100)]
    expected = sorted(arr)
    assert [kth(arr, k) for k in range(len(arr))] == expected


@pytest.mark.parametrize(
    "k, expected",
    [(0, 0), (1, 1), (2500, 2500), (4998, 4998), (4999, 4999)],
)
def test_larger_shuffled_list(k, expected):
    arr = list(range(5000))
    random.Random(1234).shuffle(arr)
    assert kth(arr, k) == expected


def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize(
    "arr, k",
    [
        ([1], 1),
        ([3, 1, 2], 3),
        ([3, 1, 2], 10),
        ([5, 5, 5], 3),
    ],
)
def test_k_past_end_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        kth(arr, k)
