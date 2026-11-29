import itertools
import random
from collections import Counter

import pytest

from quicksort import quicksort


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([0], [0]),
        ([-1], [-1]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([2, 2], [2, 2]),
        ([1, 2, 3], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 1, 3], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([3, 1, 2], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([5, 3, 8, 1, 9, 2], [1, 2, 3, 5, 8, 9]),
        ([-3, -1, -2], [-3, -2, -1]),
        ([0, -5, 5, -10, 10], [-10, -5, 0, 5, 10]),
        ([10, 9, 100, 1], [1, 9, 10, 100]),
    ],
)
def test_sorts_basic_inputs(arr, expected):
    assert quicksort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 1, 1, 1], [1, 1, 1, 1]),
        ([3, 1, 3, 1, 3], [1, 1, 3, 3, 3]),
        ([2, 3, 2, 1, 2], [1, 2, 2, 2, 3]),
        ([5, 1, 1, 5, 5, 1], [1, 1, 1, 5, 5, 5]),
        ([0, -1, 0, -1], [-1, -1, 0, 0]),
        ([4, 2, 4, 4, 2, 9, 9], [2, 2, 4, 4, 4, 9, 9]),
    ],
)
def test_preserves_duplicates(arr, expected):
    assert quicksort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([10**30, -(10**30), 0], [-(10**30), 0, 10**30]),
        ([2**63, 2**63 - 1, 2**63 + 1], [2**63 - 1, 2**63, 2**63 + 1]),
        ([-(2**63), -(2**63) - 1], [-(2**63) - 1, -(2**63)]),
    ],
)
def test_large_integers(arr, expected):
    assert quicksort(arr) == expected


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5])
def test_all_permutations(length):
    expected = list(range(length))
    for perm in itertools.permutations(expected):
        assert quicksort(list(perm)) == expected


def test_all_small_sequences_with_repeats():
    for arr in itertools.product([-1, 0, 1], repeat=5):
        result = quicksort(list(arr))
        assert result == sorted(arr)


def test_already_sorted_moderate_size():
    assert quicksort(list(range(200))) == list(range(200))


def test_reverse_sorted_moderate_size():
    assert quicksort(list(range(199, -1, -1))) == list(range(200))


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(500)]
    result = quicksort(arr)
    assert result == sorted(arr)
    assert Counter(result) == Counter(arr)


@pytest.mark.parametrize(
    "arr",
    [
        [3, 1, 2],
        [1, 2, 3],
        [2, 2, 1],
        [7],
    ],
)
def test_does_not_mutate_input(arr):
    original = list(arr)
    quicksort(arr)
    assert arr == original


@pytest.mark.parametrize("arr", [[], [1], [1, 2, 3]])
def test_returns_new_list(arr):
    result = quicksort(arr)
    assert isinstance(result, list)
    assert result is not arr


def test_repeated_calls_are_independent():
    first = quicksort([])
    first.append(99)
    assert quicksort([]) == []


def test_idempotent():
    once = quicksort([4, -2, 4, 0])
    assert once == [-2, 0, 4, 4]
    assert quicksort(once) == [-2, 0, 4, 4]


@pytest.mark.parametrize(
    "arr",
    [
        [1, "a"],
        ["a", 1],
        [1, None],
    ],
)
def test_incomparable_elements_raise_type_error(arr):
    with pytest.raises(TypeError):
        quicksort(arr)


def test_non_sequence_raises_type_error():
    with pytest.raises(TypeError):
        quicksort(5)
