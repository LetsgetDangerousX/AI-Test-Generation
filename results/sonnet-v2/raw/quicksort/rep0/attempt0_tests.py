import itertools
import random

import pytest

from quicksort import quicksort


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([0], [0]),
        ([-7], [-7]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([2, 2], [2, 2]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([3, 1, 4, 5, 2], [1, 2, 3, 4, 5]),
        ([1, 5, 3, 2, 4], [1, 2, 3, 4, 5]),
        ([5, 1, 3, 2, 4], [1, 2, 3, 4, 5]),
        ([10, -1, 7, 0, -20], [-20, -1, 0, 7, 10]),
        ([-1, -5, -3, -2, -4], [-5, -4, -3, -2, -1]),
        ([100, 3, 50, 7], [3, 7, 50, 100]),
    ],
)
def test_sorts_basic_inputs(arr, expected):
    assert quicksort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([3, 3, 3, 3], [3, 3, 3, 3]),
        ([3, 1, 3, 2, 3], [1, 2, 3, 3, 3]),
        ([1, 3, 2, 3, 1], [1, 1, 2, 3, 3]),
        ([2, 1, 2, 1, 2, 1], [1, 1, 1, 2, 2, 2]),
        ([0, -1, 0, -1], [-1, -1, 0, 0]),
        ([5, 9, 9, 1, 1, 5], [1, 1, 5, 5, 9, 9]),
    ],
)
def test_preserves_duplicates(arr, expected):
    assert quicksort(arr) == expected


def test_handles_very_large_magnitude_integers():
    arr = [10**30, -(10**30), 0, 2**63, -(2**63)]
    assert quicksort(arr) == [-(10**30), -(2**63), 0, 2**63, 10**30]


@pytest.mark.parametrize("perm", list(itertools.permutations([1, 2, 3, 4, 5])))
def test_all_permutations_of_distinct_values(perm):
    assert quicksort(list(perm)) == [1, 2, 3, 4, 5]


@pytest.mark.parametrize(
    "perm", sorted(set(itertools.permutations([1, 1, 2, 2, 3])))
)
def test_all_permutations_with_duplicates(perm):
    assert quicksort(list(perm)) == [1, 1, 2, 2, 3]


@pytest.mark.parametrize("seed", range(20))
def test_matches_builtin_sorted_on_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(rng.randint(0, 60))]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize(
    "arr",
    [
        list(range(200)),
        list(range(199, -1, -1)),
    ],
)
def test_moderately_long_ordered_inputs(arr):
    assert quicksort(arr) == list(range(200))


def test_long_all_equal_input():
    assert quicksort([7] * 200) == [7] * 200


@pytest.mark.parametrize(
    "arr",
    [
        [3, 1, 2],
        [1, 2, 3],
        [2, 2, 1],
        [1],
    ],
)
def test_does_not_mutate_input(arr):
    original = list(arr)
    quicksort(arr)
    assert arr == original


@pytest.mark.parametrize("arr", [[], [1], [1, 2, 3]])
def test_returns_new_list_object(arr):
    result = quicksort(arr)
    assert isinstance(result, list)
    assert result is not arr


def test_repeated_calls_are_independent():
    first = quicksort([])
    first.append(99)
    assert quicksort([]) == []
    assert quicksort([2, 1]) == [1, 2]


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        quicksort([1, "a"])


def test_non_sequence_input_raises_type_error():
    with pytest.raises(TypeError):
        quicksort(5)
