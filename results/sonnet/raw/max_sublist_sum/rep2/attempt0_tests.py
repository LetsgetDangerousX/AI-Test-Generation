import itertools
import pytest

from max_sublist_sum import max_sublist_sum


def brute(arr):
    return max(sum(arr[i:j]) for i in range(len(arr) + 1) for j in range(i, len(arr) + 1))


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([4, -5, 2, 1, -1, 3], 5),
        ([], 0),
        ([5], 5),
        ([-5], 0),
        ([0], 0),
        ([-1, -2, -3], 0),
        ([1, 2, 3], 6),
        ([1, 2, 3, -10], 6),
        ([-10, 1, 2, 3], 6),
        ([2, -1, 2], 3),
        ([2, -3, 2], 2),
        ([3, -3, 3], 3),
        ([1, -1, 1, -1, 1], 1),
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
        ([5, -1, -1, -1, -1, 5], 6),
        ([5, -5, 5], 5),
        ([5, -6, 5], 5),
        ([0, 0, 0], 0),
        ([10**12, -1, 10**12], 2 * 10**12 - 1),
        ([-1, 0, -1], 0),
        ([3, -1, -1, 4], 5),
        ([3, -2, -2, 4], 4),
    ],
)
def test_examples(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_all_small_arrays_match_bruteforce():
    for n in range(0, 6):
        for arr in itertools.product([-3, -1, 0, 2, 4], repeat=n):
            arr = list(arr)
            assert max_sublist_sum(arr) == brute(arr), arr


def test_does_not_mutate_input():
    arr = [1, -2, 3]
    max_sublist_sum(arr)
    assert arr == [1, -2, 3]


def test_large_input():
    assert max_sublist_sum([1] * 10000) == 10000
    assert max_sublist_sum([-1] * 10000) == 0


def test_non_iterable_raises():
    with pytest.raises(TypeError):
        max_sublist_sum(None)


def test_non_numeric_element_raises():
    with pytest.raises(TypeError):
        max_sublist_sum([1, "a"])
