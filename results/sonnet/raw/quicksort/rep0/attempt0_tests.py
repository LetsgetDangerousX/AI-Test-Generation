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
        ([0, -1, 1], [-1, 0, 1]),
        ([10**12, -10**12, 0], [-10**12, 0, 10**12]),
        ([1, 3, 2, 3, 1], [1, 1, 2, 3, 3]),
        ([4, 1, 4, 1, 4], [1, 1, 4, 4, 4]),
        ([2, 1, 2], [1, 2, 2]),
        ([1, 2, 1], [1, 1, 2]),
        ([5, 1, 4, 2, 8, 5, 5], [1, 2, 4, 5, 5, 5, 8]),
    ],
)
def test_various(arr, expected):
    assert quicksort(arr) == expected


def test_pivot_is_smallest():
    assert quicksort([1, 9, 5, 3]) == [1, 3, 5, 9]


def test_pivot_is_largest():
    assert quicksort([9, 1, 5, 3]) == [1, 3, 5, 9]


def test_pivot_is_duplicate_preserved_count():
    result = quicksort([2, 2, 1, 2, 3, 2])
    assert result == [1, 2, 2, 2, 2, 3]
    assert len(result) == 6


def test_input_not_mutated():
    arr = [3, 1, 2, 3]
    copy = list(arr)
    quicksort(arr)
    assert arr == copy


def test_returns_new_list():
    arr = [1, 2, 3]
    assert quicksort(arr) is not arr


def test_returns_list_type():
    assert isinstance(quicksort([2, 1]), list)


def test_large_sorted_input_moderate():
    arr = list(range(300))
    assert quicksort(arr) == arr


def test_large_reversed_input_moderate():
    arr = list(range(300, 0, -1))
    assert quicksort(arr) == list(range(1, 301))


def test_random_seeded_matches_sorted():
    rng = random.Random(12345)
    for _ in range(50):
        n = rng.randint(0, 60)
        arr = [rng.randint(-20, 20) for _ in range(n)]
        assert quicksort(arr) == sorted(arr)


def test_many_duplicates_seeded():
    rng = random.Random(7)
    arr = [rng.randint(0, 3) for _ in range(200)]
    assert quicksort(arr) == sorted(arr)


def test_idempotent():
    arr = [4, 2, 9, 2, 0, -3]
    once = quicksort(arr)
    assert quicksort(once) == once
