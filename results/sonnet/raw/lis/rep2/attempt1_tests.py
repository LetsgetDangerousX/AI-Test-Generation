import itertools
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
    ([10, 9, 2, 5, 3, 7, 101, 18], 4),
    ([3, 1, 2], 2),
    ([1, 3, 2], 2),
    ([2, 3, 1], 2),
    ([1, 5, 2, 3, 4], 4),
    ([5, 1, 2, 3, 4], 4),
    ([1, 2, 3, 0], 3),
    ([-3, -1, -2, 0], 3),
    ([-5, -4, -3], 3),
    ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
    ([1, 10, 2, 3, 4, 5, 6], 6),
    ([6, 7, 8, 1, 2, 3, 4, 5], 5),
    ([4, 5, 1, 2, 3], 3),
    ([1, 6, 2, 7, 3, 8, 4, 9], 5),
    ([100, 1, 101, 2, 102, 3], 3),
    ([2, 1, 4, 3, 6, 5], 3),
    ([3, 2, 1, 4, 5], 3),
])
def test_cases(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize("arr,expected", [
    ([2, 2], 1),
    ([1, 1, 1], 1),
    ([1, 2, 2], 2),
    ([1, 2, 2, 3], 3),
    ([3, 3, 3, 4], 2),
])
def test_duplicates_skip_branch(arr, expected):
    # Outside the precondition, but exercises the "no update" branch.
    assert lis(arr) == expected


def test_tuple_input():
    assert lis((1, 3, 2, 4)) == 3


def test_does_not_mutate():
    a = [3, 1, 2, 5, 4]
    lis(a)
    assert a == [3, 1, 2, 5, 4]


def test_all_permutations_of_5():
    for p in itertools.permutations(range(5)):
        assert lis(list(p)) == brute(p), p


def test_some_permutations_of_7():
    for k, p in enumerate(itertools.permutations(range(7))):
        if k % 37 == 0:
            assert lis(list(p)) == brute(p), p


def test_nonconsecutive_values_permutations():
    vals = [-10, 3, 50, 7, 1000]
    for p in itertools.permutations(vals):
        assert lis(list(p)) == brute(p), p


def test_long_increasing():
    assert lis(list(range(200))) == 200


def test_long_decreasing():
    assert lis(list(range(200, 0, -1))) == 1
