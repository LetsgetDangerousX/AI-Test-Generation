import itertools

import pytest

from lis import lis


def reference_lis(arr):
    n = len(arr)
    if n == 0:
        return 0
    best = [1] * n
    for i in range(n):
        for j in range(i):
            if arr[j] < arr[i]:
                best[i] = max(best[i], best[j] + 1)
    return max(best)


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], 0),
        ([5], 1),
        ([-5], 1),
        ([0], 1),
        ([1, 2], 2),
        ([2, 1], 1),
        ([1, 2, 3, 4], 4),
        ([4, 3, 2, 1], 1),
        ([4, 1, 5, 3, 7, 6, 2], 3),
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
        ([-3, -1, -2, 0], 3),
        ([1, 3, 2, 4], 3),
        ([2, 1, 3], 2),
        ([3, 1, 2], 2),
        ([1, 3, 2], 2),
        ([2, 3, 1], 2),
        ([3, 2, 1, 4], 2),
        ([5, 6, 7, 1, 2, 3, 4], 4),
        ([1, 2, 3, 10, 4, 5, 6], 6),
        ([10, 1, 2, 3, 4], 4),
        ([1, 5, 2, 6, 3, 7, 4, 8], 5),
        ([100, -100, 50, -50, 0], 3),
        ([7, 8, 1, 2, 3, 9], 4),
    ],
)
def test_known_values(arr, expected):
    assert lis(arr) == expected


def test_spec_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


def test_long_increasing():
    arr = list(range(50))
    assert lis(arr) == 50


def test_long_decreasing():
    arr = list(range(50, 0, -1))
    assert lis(arr) == 1


def test_large_values():
    assert lis([10**12, -10**12, 0, 10**13]) == 3


def test_tuple_input():
    assert lis((3, 1, 2, 5, 4)) == 3


def test_range_input():
    assert lis(range(10)) == 10


def test_input_not_mutated():
    arr = [4, 1, 5, 3, 7, 6, 2]
    copy = list(arr)
    lis(arr)
    assert arr == copy


def test_interleaved_two_runs():
    assert lis([1, 10, 2, 9, 3, 8, 4, 7]) == 5


def test_replace_end_then_extend():
    assert lis([5, 7, 6, 1, 2, 3]) == 3
    assert lis([2, 5, 3, 7, 4, 8]) == 4


def test_duplicates_not_strictly_increasing_branch():
    # Outside the precondition, but exercises the "no update" branch.
    assert lis([1, 2, 2]) == 2
    assert lis([2, 2]) == 1
    assert lis([3, 3, 3]) == 1


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6, 7])
def test_all_permutations_match_reference(n):
    for perm in itertools.permutations(range(n)):
        assert lis(list(perm)) == reference_lis(perm), perm


def test_permutations_with_offsets_and_negatives():
    for perm in itertools.permutations([-7, -2, 0, 4, 9]):
        assert lis(list(perm)) == reference_lis(perm), perm


def test_pseudorandom_fixed_seed():
    import random

    rng = random.Random(12345)
    for _ in range(100):
        n = rng.randint(0, 30)
        arr = rng.sample(range(-100, 100), n)
        assert lis(arr) == reference_lis(arr), arr
