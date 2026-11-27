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
        ([1, 2, 3, 4, 5], 0, 1),
        ([1, 2, 3, 4, 5], 2, 3),
        ([1, 2, 3, 4, 5], 4, 5),
        ([5, 4, 3, 2, 1], 0, 1),
        ([5, 4, 3, 2, 1], 2, 3),
        ([5, 4, 3, 2, 1], 4, 5),
    ],
)
def test_basic_cases(arr, k, expected):
    assert kth(arr, k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9])),
)
def test_every_index_of_shuffled_list(k, expected):
    assert kth([5, 9, 1, 7, 3, 8, 2, 6, 4], k) == expected


@pytest.mark.parametrize(
    "k, expected",
    list(enumerate([1, 1, 3, 3, 3, 5, 5, 8])),
)
def test_every_index_with_duplicates(k, expected):
    assert kth([3, 5, 1, 3, 8, 1, 5, 3], k) == expected


@pytest.mark.parametrize("k", [0, 1, 2, 3, 4])
def test_all_equal_elements(k):
    assert kth([4, 4, 4, 4, 4], k) == 4


@pytest.mark.parametrize(
    "k, expected",
    [(0, 2), (1, 5), (2, 5), (3, 5), (4, 9)],
)
def test_duplicate_pivot_boundaries(k, expected):
    assert kth([5, 9, 5, 2, 5], k) == expected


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


@pytest.mark.parametrize("perm", list(itertools.permutations([1, 2, 3, 4])))
def test_all_permutations(perm):
    assert [kth(list(perm), k) for k in range(4)] == [1, 2, 3, 4]


@pytest.mark.parametrize(
    "values",
    list(itertools.product([0, 1, 2], repeat=4)),
)
def test_all_small_lists_with_repeats(values):
    expected = sorted(values)
    assert [kth(list(values), k) for k in range(4)] == expected


@pytest.mark.parametrize("seed", range(20))
def test_matches_sorted_on_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(rng.randint(1, 40))]
    expected = sorted(arr)
    assert [kth(arr, k) for k in range(len(arr))] == expected


@pytest.mark.parametrize("k", [0, 1, 100, 198, 199])
def test_longer_sorted_input(k):
    assert kth(list(range(200)), k) == k


@pytest.mark.parametrize("k", [0, 1, 100, 198, 199])
def test_longer_reverse_sorted_input(k):
    assert kth(list(range(199, -1, -1)), k) == k


@pytest.mark.parametrize("k", [0, 2, 5])
def test_input_is_not_mutated(k):
    arr = [4, 1, 6, 1, 9, 3]
    kth(arr, k)
    assert arr == [4, 1, 6, 1, 9, 3]


def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize("k", [3, 4, 100])
def test_k_too_large_raises_index_error(k):
    with pytest.raises(IndexError):
        kth([2, 1, 3], k)


@pytest.mark.parametrize("k", [-1, -3, -100])
def test_negative_k_raises_index_error(k):
    with pytest.raises(IndexError):
        kth([2, 1, 3], k)
