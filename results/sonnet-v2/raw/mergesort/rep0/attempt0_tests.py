import itertools
import random
from collections import Counter

import pytest

from mergesort import mergesort


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([0], [0]),
        ([-5], [-5]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([2, 2], [2, 2]),
        ([1, 2, 3], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 1, 3], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([3, 1, 2], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6]),
        ([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5], [1, 1, 2, 3, 3, 4, 5, 5, 5, 6, 9]),
        ([7, 7, 7, 7, 7], [7, 7, 7, 7, 7]),
        ([2, 1, 2, 1, 2, 1], [1, 1, 1, 2, 2, 2]),
        ([-1, -3, -2], [-3, -2, -1]),
        ([0, -10, 10, -5, 5], [-10, -5, 0, 5, 10]),
        ([100, 1, 50, 2], [1, 2, 50, 100]),
        ([10, 9, 2, 1], [1, 2, 9, 10]),
    ],
)
def test_sorts_examples(arr, expected):
    assert mergesort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        # Left half is exhausted first, leaving a long right tail.
        ([1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4, 5, 6, 7]),
        # Right half is exhausted first, leaving a long left tail.
        ([5, 6, 7, 8, 1, 2, 3, 4], [1, 2, 3, 4, 5, 6, 7, 8]),
        # Interleaved halves.
        ([1, 3, 5, 7, 2, 4, 6, 8], [1, 2, 3, 4, 5, 6, 7, 8]),
        # Smallest element at the very end.
        ([2, 3, 4, 5, 1], [1, 2, 3, 4, 5]),
        # Largest element at the very start.
        ([5, 1, 2, 3, 4], [1, 2, 3, 4, 5]),
    ],
)
def test_merge_tail_handling(arr, expected):
    assert mergesort(arr) == expected


def test_large_magnitude_integers():
    arr = [10**30, -(10**30), 0, 2**63, -(2**63) - 1]
    expected = [-(10**30), -(2**63) - 1, 0, 2**63, 10**30]
    assert mergesort(arr) == expected


@pytest.mark.parametrize("size", range(0, 7))
def test_all_permutations(size):
    expected = list(range(size))
    for perm in itertools.permutations(expected):
        assert mergesort(list(perm)) == expected


@pytest.mark.parametrize("size", range(0, 7))
def test_all_sequences_with_duplicates(size):
    for values in itertools.product(range(3), repeat=size):
        expected = [0] * values.count(0) + [1] * values.count(1) + [2] * values.count(2)
        assert mergesort(list(values)) == expected


@pytest.mark.parametrize("seed", range(10))
def test_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(rng.randint(2, 200))]
    original = list(arr)
    result = mergesort(arr)
    assert result == sorted(original)
    assert Counter(result) == Counter(original)


def test_large_reversed_input():
    arr = list(range(10000, 0, -1))
    assert mergesort(arr) == list(range(1, 10001))


@pytest.mark.parametrize(
    "arr",
    [
        [2, 1],
        [3, 1, 2],
        [5, 4, 3, 2, 1],
        [1, 3, 2, 3, 1],
    ],
)
def test_does_not_mutate_input(arr):
    original = list(arr)
    mergesort(arr)
    assert arr == original


def test_returns_list():
    result = mergesort([3, 1, 2])
    assert isinstance(result, list)


class TaggedInt(int):
    def __new__(cls, value, tag):
        obj = super().__new__(cls, value)
        obj.tag = tag
        return obj


@pytest.mark.parametrize(
    "values",
    [
        [1, 1],
        [2, 1, 2, 1],
        [3, 3, 3, 3, 3],
        [2, 1, 3, 1, 2, 3, 1],
    ],
)
def test_sort_is_stable(values):
    arr = [TaggedInt(value, index) for index, value in enumerate(values)]
    result = mergesort(arr)
    expected = sorted((value, index) for index, value in enumerate(values))
    assert [(int(item), item.tag) for item in result] == expected


@pytest.mark.parametrize("bad_input", [None, 5, 3.5])
def test_non_sequence_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        mergesort(bad_input)


@pytest.mark.parametrize("bad_input", [[1, "a"], [None, 1], [3, 2, "1"]])
def test_incomparable_elements_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        mergesort(bad_input)
