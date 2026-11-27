import random
from itertools import combinations, permutations

import pytest

from lis import lis


def brute_force_lis(arr):
    for size in range(len(arr), 0, -1):
        for combo in combinations(arr, size):
            if all(a < b for a, b in zip(combo, combo[1:])):
                return size
    return 0


def test_docstring_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


@pytest.mark.parametrize("arr", [[], ()])
def test_empty_sequence(arr):
    assert lis(arr) == 0


@pytest.mark.parametrize("value", [0, 1, -1, 10**30, -(10**30)])
def test_single_element(value):
    assert lis([value]) == 1


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2], 2),
        ([2, 1], 1),
        ([1, 2, 3], 3),
        ([1, 3, 2], 2),
        ([2, 1, 3], 2),
        ([2, 3, 1], 2),
        ([3, 1, 2], 2),
        ([3, 2, 1], 1),
    ],
)
def test_small_sequences(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        # a smaller tail must replace a larger one
        ([1, 5, 2, 3], 3),
        ([1, 100, 2, 3, 4], 4),
        ([10, 1, 2, 3], 3),
        # small late values must not destroy a longer subsequence
        ([5, 6, 7, 1, 2], 3),
        ([5, 6, 7, 1, 8], 4),
        ([4, 5, 6, 1, 2, 3], 3),
        ([4, 5, 6, 1, 2, 3, 7], 4),
        # a later start eventually wins
        ([7, 8, 1, 2, 3], 3),
        ([5, 1, 6, 2, 7, 3, 4], 4),
        # a new minimum in the middle
        ([1, 2, 0, 3], 3),
        ([3, 4, 1, 5], 3),
        # the best subsequence does not include the last element
        ([1, 2, 3, 0], 3),
        # the best subsequence does not include the first element
        ([9, 1, 2, 3], 3),
        # classic examples
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([10, 22, 9, 33, 21, 50, 41, 60], 5),
        ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
        # alternating patterns
        ([1, 10, 2, 9, 3, 8, 4, 7, 5, 6], 6),
        ([2, 1, 4, 3, 6, 5, 8, 7], 4),
    ],
)
def test_known_cases(arr, expected):
    assert lis(arr) == expected


# Repeated values fall outside the precondition. These inputs are chosen so
# that the strictly increasing and non-decreasing answers are identical.
# A repeat of an existing tail value must leave the tracked tails intact.
@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 3, 2], 2),
        ([1, 2, 3, 1], 3),
        ([1, 5, 6, 1, 7], 4),
        ([4, 5, 6, 4, 1, 2], 3),
    ],
)
def test_repeated_tail_value_keeps_longest(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-5, -4, -3, -2, -1], 5),
        ([-1, -2, -3, -4, -5], 1),
        ([-3, 5, -10, 0, 7], 3),
        ([0, -1, 1, -2, 2], 3),
        ([-(10**20), 0, 10**20], 3),
    ],
)
def test_negative_and_large_values(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize("n", [1, 2, 10, 500])
def test_strictly_increasing(n):
    assert lis(list(range(n))) == n


@pytest.mark.parametrize("n", [1, 2, 10, 500])
def test_strictly_decreasing(n):
    assert lis(list(range(n, 0, -1))) == 1


def test_accepts_tuple():
    assert lis((4, 1, 5, 3, 7, 6, 2)) == 3


def test_accepts_range():
    assert lis(range(20)) == 20


def test_does_not_mutate_input():
    arr = [4, 1, 5, 3, 7, 6, 2]
    lis(arr)
    assert arr == [4, 1, 5, 3, 7, 6, 2]


def test_repeated_calls_are_independent():
    assert lis([1, 2, 3, 4]) == 4
    assert lis([2, 1]) == 1
    assert lis([]) == 0


@pytest.mark.parametrize("n", range(7))
def test_all_permutations_match_brute_force(n):
    for perm in permutations(range(n)):
        arr = list(perm)
        assert lis(arr) == brute_force_lis(arr), arr


@pytest.mark.parametrize("seed", range(40))
def test_random_unique_sequences_match_brute_force(seed):
    rng = random.Random(seed)
    arr = rng.sample(range(-100, 100), rng.randint(7, 12))
    assert lis(arr) == brute_force_lis(arr)


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_sequence_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        lis(bad_input)
