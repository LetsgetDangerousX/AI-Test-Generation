import itertools
import pytest

from max_sublist_sum import max_sublist_sum


def brute(arr):
    return max(sum(arr[i:j]) for i in range(len(arr) + 1) for j in range(i, len(arr) + 1))


@pytest.mark.parametrize(
    "arr,expected",
    [
        ([], 0),
        ([0], 0),
        ([5], 5),
        ([-5], 0),
        ([-1, -2, -3], 0),
        ([1, 2, 3], 6),
        ([4, -5, 2, 1, -1, 3], 5),
        ([-1, 2], 2),
        ([2, -1], 2),
        ([2, -1, 2], 3),
        ([2, -3, 2], 2),
        ([2, -2, 2], 2),
        ([3, -1, -1, 5], 6),
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
        ([5, -10, 4], 5),
        ([4, -10, 5], 5),
        ([0, 0, 0], 0),
        ([-3, 0, -2], 0),
        ([1, -1, 1, -1, 1], 1),
        ([10, -3, -3, -3, 10], 11),
        ([10, -3, -3, -4, 10], 10),
        ([10**12, -1, 10**12], 2 * 10**12 - 1),
    ],
)
def test_known(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


def test_does_not_mutate():
    a = [1, -2, 3]
    max_sublist_sum(a)
    assert a == [1, -2, 3]


def test_exhaustive_small():
    vals = [-3, -1, 0, 2, 4]
    for n in range(0, 6):
        for arr in itertools.product(vals, repeat=n):
            arr = list(arr)
            assert max_sublist_sum(arr) == brute(arr), arr


def test_large_input():
    arr = [1] * 10000
    assert max_sublist_sum(arr) == 10000
    assert max_sublist_sum([-1] * 10000) == 0


def test_result_is_int():
    assert isinstance(max_sublist_sum([1, 2]), int)
