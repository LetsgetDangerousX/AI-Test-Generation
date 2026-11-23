import itertools
import random

import pytest

from lis import lis


def brute(arr):
    n = len(arr)
    best = 0
    for r in range(n + 1):
        for comb in itertools.combinations(arr, r):
            if all(comb[i] < comb[i + 1] for i in range(len(comb) - 1)):
                best = max(best, r)
    return best


def test_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


def test_empty():
    assert lis([]) == 0


def test_single():
    assert lis([5]) == 1


def test_two_increasing():
    assert lis([1, 2]) == 2


def test_two_decreasing():
    assert lis([2, 1]) == 1


@pytest.mark.parametrize("arr,expected", [
    ([1, 2, 3, 4, 5], 5),
    ([5, 4, 3, 2, 1], 1),
    ([1, 3, 2], 2),
    ([2, 3, 1], 2),
    ([3, 1, 2], 2),
    ([10, 9, 2, 5, 3, 7, 101, 18], 4),
    ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
    ([-3, -1, -2, 0, -5], 3),
    ([3, 4, 1, 2], 2),
    ([1, 5, 2, 3, 4], 4),
    ([1, 2, 5, 3, 4], 4),
    ([5, 6, 7, 1, 2, 3, 4], 4),
    ([1, 100, 2, 99, 3, 98], 4),
    ([-10, 5, -20, 6, -30, 7], 4),
    ([2, 1, 4, 3, 6, 5, 8, 7], 4),
    ([10, 20, 30, 5, 6, 7, 8], 4),
    ([1, 9, 2, 8, 3, 7, 4, 6, 5], 5),
    ([1, 5, 6, 3, 4], 3),
    ([1, 5, 6, 3, 4, 7], 4),
    ([1, 5, 6, 3, 4, 2, 8], 4),
    ([5, 1, 6, 2, 7, 3, 8, 4], 4),
])
def test_known(arr, expected):
    assert lis(arr) == expected


# Inputs outside the precondition (duplicates): these exercise the branch
# where an element is not placed in `ends`.
@pytest.mark.parametrize("arr,expected", [
    ([2, 2], 1),
    ([1, 2, 2], 2),
    ([1, 1, 1], 1),
    ([1, 2, 2, 3], 3),
])
def test_duplicates_not_extending(arr, expected):
    assert lis(arr) == expected


def test_tuple_input():
    assert lis((3, 1, 2, 4)) == 3


def test_does_not_mutate():
    a = [4, 1, 5, 3, 7, 6, 2]
    lis(a)
    assert a == [4, 1, 5, 3, 7, 6, 2]


def test_large_increasing():
    assert lis(list(range(100))) == 100


def test_large_decreasing():
    assert lis(list(range(100, 0, -1))) == 1


def test_negative_values_increasing():
    assert lis([-5, -4, -3, -2]) == 4


def test_all_permutations_of_five():
    for p in itertools.permutations(range(5)):
        assert lis(list(p)) == brute(list(p)), p


def test_all_permutations_of_six():
    for p in itertools.permutations(range(6)):
        assert lis(list(p)) == brute(list(p)), p


def test_random_unique_seeded():
    rng = random.Random(12345)
    for _ in range(60):
        n = rng.randint(0, 12)
        arr = rng.sample(range(-50, 50), n)
        assert lis(arr) == brute(arr), arr
