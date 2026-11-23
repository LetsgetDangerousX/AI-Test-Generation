import random

import pytest

from quicksort import quicksort


def test_empty():
    assert quicksort([]) == []


def test_single():
    assert quicksort([5]) == [5]


def test_two_sorted():
    assert quicksort([1, 2]) == [1, 2]


def test_two_reversed():
    assert quicksort([2, 1]) == [1, 2]


def test_two_equal():
    assert quicksort([3, 3]) == [3, 3]


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([3, 1, 2], [1, 2, 3]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([2, 3, 1, 3, 2], [1, 2, 2, 3, 3]),
        ([7, 7, 7, 7], [7, 7, 7, 7]),
        ([-1, -5, 3, 0], [-5, -1, 0, 3]),
        ([0, -1, 1], [-1, 0, 1]),
        ([1, 2, 1, 2, 1], [1, 1, 1, 2, 2]),
        ([10, -10, 10, -10], [-10, -10, 10, 10]),
        ([2, 1, 2], [1, 2, 2]),
        ([2, 2, 1], [1, 2, 2]),
        ([1, 3, 2, 3, 1], [1, 1, 2, 3, 3]),
        ([2**40, -2**40, 0], [-2**40, 0, 2**40]),
    ],
)
def test_various(arr, expected):
    assert quicksort(arr) == expected


def test_duplicates_preserved_count():
    arr = [4, 4, 1, 4, 2, 2]
    result = quicksort(arr)
    assert result == [1, 2, 2, 4, 4, 4]
    assert len(result) == len(arr)


def test_does_not_mutate_input():
    arr = [3, 1, 2]
    quicksort(arr)
    assert arr == [3, 1, 2]


def test_returns_new_list():
    arr = [1, 2, 3]
    assert quicksort(arr) is not arr


def test_random_seeded():
    rng = random.Random(12345)
    for _ in range(50):
        arr = [rng.randint(-20, 20) for _ in range(rng.randint(0, 40))]
        assert quicksort(arr) == sorted(arr)


def test_larger_sorted_input():
    arr = list(range(200))
    assert quicksort(arr) == arr


def test_larger_reverse_input():
    arr = list(range(200, 0, -1))
    assert quicksort(arr) == list(range(1, 201))


def test_many_duplicates():
    arr = [1, 0] * 100
    assert quicksort(arr) == [0] * 100 + [1] * 100


def test_non_list_none_raises():
    with pytest.raises(TypeError):
        quicksort([1, None, 2])
