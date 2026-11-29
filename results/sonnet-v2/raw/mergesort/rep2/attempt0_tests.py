import itertools
import random

import pytest

from mergesort import mergesort


class TaggedInt(int):
    """An int carrying a label, used to observe the order of equal elements."""

    def __new__(cls, value, tag):
        obj = super().__new__(cls, value)
        obj.tag = tag
        return obj


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([7], [7]),
        ([0], [0]),
        ([-3], [-3]),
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
        ([4, 5, 6, 1, 2, 3], [1, 2, 3, 4, 5, 6]),
        ([1, 3, 5, 2, 4, 6], [1, 2, 3, 4, 5, 6]),
        ([3, 1, 4, 1, 5, 9, 2, 6, 5, 3], [1, 1, 2, 3, 3, 4, 5, 5, 6, 9]),
        ([5, 5, 5, 5, 5], [5, 5, 5, 5, 5]),
        ([2, 1, 2, 1, 2], [1, 1, 2, 2, 2]),
        ([-1, -5, -3, -2, -4], [-5, -4, -3, -2, -1]),
        ([0, -1, 1, -2, 2], [-2, -1, 0, 1, 2]),
        ([10**30, -(10**30), 0], [-(10**30), 0, 10**30]),
        ([100, 20, 3], [3, 20, 100]),
        ([9, 1, 2, 3, 4], [1, 2, 3, 4, 9]),
        ([2, 3, 4, 5, 1], [1, 2, 3, 4, 5]),
    ],
)
def test_sorts_to_expected(arr, expected):
    assert mergesort(arr) == expected


@pytest.mark.parametrize("size", range(0, 8))
def test_all_permutations(size):
    expected = list(range(size))
    for perm in itertools.permutations(expected):
        assert mergesort(list(perm)) == expected


@pytest.mark.parametrize("size", range(1, 7))
def test_all_sequences_with_duplicates(size):
    for values in itertools.product(range(3), repeat=size):
        expected = [0] * values.count(0) + [1] * values.count(1) + [2] * values.count(2)
        assert mergesort(list(values)) == expected


@pytest.mark.parametrize("size", [15, 16, 17, 100, 1001])
def test_reversed_large_input(size):
    assert mergesort(list(range(size - 1, -1, -1))) == list(range(size))


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_seeded_random_input(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(500)]
    expected = sorted(arr)
    assert mergesort(arr) == expected


@pytest.mark.parametrize(
    "arr",
    [
        [2, 1],
        [3, 1, 2],
        [5, 4, 3, 2, 1],
        [1, 3, 1, 2],
    ],
)
def test_does_not_mutate_input(arr):
    original = list(arr)
    mergesort(arr)
    assert arr == original


def test_returns_list():
    result = mergesort([3, 1, 2])
    assert isinstance(result, list)
    assert result == [1, 2, 3]


def test_repeated_calls_are_independent():
    assert mergesort([3, 2, 1]) == [1, 2, 3]
    assert mergesort([6, 5, 4]) == [4, 5, 6]


def test_equal_elements_keep_original_order():
    arr = [
        TaggedInt(2, "a"),
        TaggedInt(1, "b"),
        TaggedInt(2, "c"),
        TaggedInt(1, "d"),
        TaggedInt(2, "e"),
    ]
    result = mergesort(arr)
    assert [(int(x), x.tag) for x in result] == [
        (1, "b"),
        (1, "d"),
        (2, "a"),
        (2, "c"),
        (2, "e"),
    ]


def test_none_raises_type_error():
    with pytest.raises(TypeError):
        mergesort(None)


def test_non_sequence_raises_type_error():
    with pytest.raises(TypeError):
        mergesort(5)


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        mergesort([1, "a"])
