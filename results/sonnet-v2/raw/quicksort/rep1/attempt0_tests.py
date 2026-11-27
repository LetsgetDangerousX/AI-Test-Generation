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
        ([1, 2, 3], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 1, 3], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([3, 1, 2], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
    ],
)
def test_small_inputs(arr, expected):
    assert quicksort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([3, 1, 3, 2, 3], [1, 2, 3, 3, 3]),
        ([5, 5, 5, 5, 5], [5, 5, 5, 5, 5]),
        ([1, 2, 1, 2, 1], [1, 1, 1, 2, 2]),
        ([2, 1, 2, 1, 2], [1, 1, 2, 2, 2]),
        ([4, 9, 4, 0, 9, 0], [0, 0, 4, 4, 9, 9]),
    ],
)
def test_duplicates_are_preserved(arr, expected):
    assert quicksort(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-1, -3, -2], [-3, -2, -1]),
        ([0, -1, 1], [-1, 0, 1]),
        ([5, -5, 0, 5, -5], [-5, -5, 0, 5, 5]),
        ([10, 2, 33, 4, 100], [2, 4, 10, 33, 100]),
    ],
)
def test_negative_zero_and_multi_digit_values(arr, expected):
    assert quicksort(arr) == expected


def test_very_large_integers():
    arr = [10**30, -(10**30), 0, 10**30 - 1, -(10**30) + 1]
    assert quicksort(arr) == [
        -(10**30),
        -(10**30) + 1,
        0,
        10**30 - 1,
        10**30,
    ]


@pytest.mark.parametrize(
    "arr",
    [
        [1, 5, 4, 3, 2],
        [5, 1, 2, 3, 4],
        [3, 5, 1, 4, 2],
    ],
)
def test_pivot_at_minimum_maximum_or_middle(arr):
    assert quicksort(arr) == [1, 2, 3, 4, 5]


def test_already_sorted_longer_input():
    assert quicksort(list(range(200))) == list(range(200))


def test_reverse_sorted_longer_input():
    assert quicksort(list(range(199, -1, -1))) == list(range(200))


def test_many_equal_elements():
    assert quicksort([7] * 200) == [7] * 200


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_seeded_random_inputs(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(300)]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize(
    "arr",
    [
        [],
        [1],
        [3, 1, 2],
        [2, 2, 1],
    ],
)
def test_input_is_not_mutated(arr):
    original = list(arr)
    quicksort(arr)
    assert arr == original


@pytest.mark.parametrize("arr", [[], [1], [1, 2, 3]])
def test_returns_new_list(arr):
    result = quicksort(arr)
    assert isinstance(result, list)
    assert result is not arr


def test_non_iterable_truthy_input_raises_type_error():
    with pytest.raises(TypeError):
        quicksort(5)


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        quicksort([1, "a"])
