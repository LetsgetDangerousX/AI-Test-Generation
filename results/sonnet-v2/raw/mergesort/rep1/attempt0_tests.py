import itertools
import random

import pytest

from mergesort import mergesort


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
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([4, 1, 3, 2], [1, 2, 3, 4]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6]),
        ([3, 1, 4, 1, 5, 9, 2, 6, 5, 3], [1, 1, 2, 3, 3, 4, 5, 5, 6, 9]),
        ([7, 7, 7, 7, 7], [7, 7, 7, 7, 7]),
        ([2, 1, 2, 1, 2], [1, 1, 2, 2, 2]),
        ([-1, -3, -2], [-3, -2, -1]),
        ([0, -5, 5, -10, 10], [-10, -5, 0, 5, 10]),
        # one half is exhausted long before the other
        ([1, 2, 3, 10, 11, 12], [1, 2, 3, 10, 11, 12]),
        ([10, 11, 12, 1, 2, 3], [1, 2, 3, 10, 11, 12]),
        # smallest and largest elements at the ends
        ([9, 5, 6, 7, 0], [0, 5, 6, 7, 9]),
        ([10**30, -(10**30), 0], [-(10**30), 0, 10**30]),
    ],
)
def test_sorts_to_exact_expected(arr, expected):
    assert mergesort(arr) == expected


@pytest.mark.parametrize("size", range(0, 7))
def test_all_permutations(size):
    expected = list(range(size))
    for perm in itertools.permutations(expected):
        assert mergesort(list(perm)) == expected


@pytest.mark.parametrize("size", range(1, 7))
def test_all_sequences_with_duplicates(size):
    for values in itertools.product([0, 1, 2], repeat=size):
        expected = [0] * values.count(0) + [1] * values.count(1) + [2] * values.count(2)
        assert mergesort(list(values)) == expected


@pytest.mark.parametrize("size", [31, 32, 33, 1000, 1001])
def test_large_shuffled_input(size):
    expected = list(range(size))
    arr = expected.copy()
    random.Random(12345).shuffle(arr)
    assert mergesort(arr) == expected


def test_large_reversed_input():
    assert mergesort(list(range(5000, 0, -1))) == list(range(1, 5001))


@pytest.mark.parametrize(
    "arr",
    [[2, 1], [3, 1, 2], [5, 4, 3, 2, 1], [1, 3, 2, 3, 1]],
)
def test_does_not_mutate_input(arr):
    original = arr.copy()
    mergesort(arr)
    assert arr == original


def test_returns_list():
    result = mergesort([3, 1, 2])
    assert type(result) is list


def test_equal_elements_keep_original_order():
    class TaggedInt(int):
        pass

    items = []
    for tag, value in enumerate([2, 1, 2, 1, 2, 1]):
        item = TaggedInt(value)
        item.tag = tag
        items.append(item)

    result = mergesort(items)

    assert [(int(x), x.tag) for x in result] == [
        (1, 1),
        (1, 3),
        (1, 5),
        (2, 0),
        (2, 2),
        (2, 4),
    ]


@pytest.mark.parametrize("bad", [None, 5])
def test_non_sequence_raises_type_error(bad):
    with pytest.raises(TypeError):
        mergesort(bad)


@pytest.mark.parametrize("bad", [[1, "a"], [None, 1], [3, 2, "1"]])
def test_incomparable_elements_raise_type_error(bad):
    with pytest.raises(TypeError):
        mergesort(bad)
