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
        ([2, 3, 1, 3, 2, 1], [1, 1, 2, 2, 3, 3]),
        ([7, 7, 7, 7], [7, 7, 7, 7]),
        ([-1, -5, 3, 0, -2], [-5, -2, -1, 0, 3]),
        ([0, 0, -1, 1, 0], [-1, 0, 0, 0, 1]),
        ([10**12, -10**12, 0], [-10**12, 0, 10**12]),
        ([1, 3, 2, 3, 1, 2, 1], [1, 1, 1, 2, 2, 3, 3]),
        ([4, 1, 4, 1, 4], [1, 1, 4, 4, 4]),
        ([2, 1, 2], [1, 2, 2]),
        ([1, 2, 1], [1, 1, 2]),
    ],
)
def test_various(arr, expected):
    assert quicksort(arr) == expected


def test_duplicates_preserve_count():
    arr = [5, 1, 5, 2, 5, 1, 5]
    result = quicksort(arr)
    assert result == [1, 1, 2, 5, 5, 5, 5]
    assert len(result) == len(arr)


def test_pivot_smallest_and_largest():
    assert quicksort([1, 9, 5, 3]) == [1, 3, 5, 9]
    assert quicksort([9, 1, 5, 3]) == [1, 3, 5, 9]


def test_input_not_mutated():
    arr = [3, 1, 2]
    quicksort(arr)
    assert arr == [3, 1, 2]


def test_returns_new_list():
    arr = [1]
    result = quicksort(arr)
    assert result == [1]
    assert result is not arr


def test_returns_list_type():
    assert isinstance(quicksort([2, 1]), list)


def test_random_seeded_matches_sorted():
    rng = random.Random(12345)
    for _ in range(50):
        arr = [rng.randint(-20, 20) for _ in range(rng.randint(0, 40))]
        assert quicksort(arr) == sorted(arr)


def test_larger_with_duplicates():
    rng = random.Random(7)
    arr = [rng.randint(0, 5) for _ in range(200)]
    assert quicksort(arr) == sorted(arr)


def test_sorted_input_moderate_size():
    arr = list(range(300))
    assert quicksort(arr) == arr


def test_reverse_input_moderate_size():
    arr = list(range(300, 0, -1))
    assert quicksort(arr) == list(range(1, 301))
