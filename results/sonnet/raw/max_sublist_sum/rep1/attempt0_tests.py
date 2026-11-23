import pytest
from max_sublist_sum import max_sublist_sum


def brute(arr):
    return max(sum(arr[i:j]) for i in range(len(arr) + 1) for j in range(i, len(arr) + 1))


def test_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


def test_empty():
    assert max_sublist_sum([]) == 0


@pytest.mark.parametrize("arr,expected", [
    ([1], 1),
    ([-1], 0),
    ([0], 0),
    ([5, 5, 5], 15),
    ([-1, -2, -3], 0),
    ([1, 2, 3, 4], 10),
    ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
    ([2, -1, 2], 3),
    ([2, -3, 2], 2),
    ([3, -3, 3], 3),
    ([3, -4, 3], 3),
    ([-5, 4], 4),
    ([4, -5], 4),
    ([1, -1, 1, -1, 1], 1),
    ([10, -5, 10], 15),
    ([10, -10, 10], 10),
    ([5, -2, -2, 5], 6),
    ([5, -3, -3, 5], 5),
    ([0, 0, 0], 0),
    ([-1, 0, -1], 0),
    ([1, 2, -10, 3, 4], 7),
    ([1, 2, -10, 3, 5], 8),
    ([-3, 7], 7),
    ([100, -1, -1, 100], 198),
    ([-1, 5, -1], 5),
])
def test_cases(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_matches_brute_force_small_grid():
    vals = [-3, 0, 2]
    import itertools
    for n in range(0, 6):
        for arr in itertools.product(vals, repeat=n):
            arr = list(arr)
            assert max_sublist_sum(arr) == brute(arr), arr


def test_does_not_mutate():
    a = [1, -2, 3]
    max_sublist_sum(a)
    assert a == [1, -2, 3]


def test_large_values():
    assert max_sublist_sum([10**12, -1, 10**12]) == 2 * 10**12 - 1


def test_long_input():
    assert max_sublist_sum([1] * 10000) == 10000
