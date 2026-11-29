import itertools
import random

import pytest

from lis import lis


def brute_force_lis(arr):
    for size in range(len(arr), 0, -1):
        for combo in itertools.combinations(arr, size):
            if all(a < b for a, b in zip(combo, combo[1:])):
                return size
    return 0


def test_docstring_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


def test_empty_list():
    assert lis([]) == 0


def test_empty_tuple():
    assert lis(()) == 0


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
def test_tiny_inputs(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
        ([3, 4, -1, 0, 6, 2, 3], 4),
        ([2, 6, 3, 4, 1, 2, 9, 5, 8], 5),
        ([1, 3, 6, 7, 9, 4, 10, 5, 6], 6),
        ([50, 3, 10, 7, 40, 80], 4),
    ],
)
def test_known_sequences(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        # A smaller value must replace an earlier tail to allow extension.
        ([5, 1, 2], 2),
        ([5, 1, 2, 3], 3),
        ([1, 5, 2, 3], 3),
        ([1, 2, 10, 3, 4], 4),
        ([10, 1, 11, 2, 12, 3, 4, 5], 5),
        # A smaller value must not shorten or inflate the best length.
        ([1, 2, 3, 0], 3),
        ([5, 6, 7, 1], 3),
        ([5, 6, 7, 1, 2], 3),
        ([10, 20, 1, 2, 30], 3),
        # A new run overtakes an older one.
        ([4, 5, 6, 1, 2, 3], 3),
        ([4, 5, 6, 1, 2, 3, 7], 4),
        ([7, 8, 9, 1, 2, 3, 4], 4),
        # A larger value must not overwrite a smaller tail.
        ([1, 2, 5, 3, 4], 4),
        ([1, 4, 2, 5, 3], 3),
        ([2, 5, 1, 3, 4], 3),
    ],
)
def test_tail_replacement(arr, expected):
    assert lis(arr) == expected


def test_subsequence_need_not_be_contiguous():
    assert lis([1, 100, 2, 99, 3, 98, 4]) == 4


# Duplicates fall outside the documented precondition. These cases pin the
# current behavior: an equal value never extends an increasing subsequence.
@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 1], 1),
        ([2, 2, 2, 2], 1),
        ([1, 2, 2], 2),
        ([1, 2, 2, 3], 3),
        ([1, 3, 1, 2], 2),
        ([1, 2, 1, 2, 3], 3),
    ],
)
def test_equal_values_do_not_extend_subsequence(arr, expected):
    assert lis(arr) == expected


def test_longest_run_at_start():
    assert lis([6, 7, 8, 9, 5, 4, 3]) == 4


def test_longest_run_at_end():
    assert lis([9, 8, 7, 1, 2, 3, 4]) == 4


def test_negative_numbers_increasing():
    assert lis([-5, -4, -3, -2, -1]) == 5


def test_negative_numbers_decreasing():
    assert lis([-1, -2, -3, -4, -5]) == 1


def test_mixed_signs():
    assert lis([0, -10, 5, -5, 10, -1, 20]) == 4


def test_very_large_integers():
    assert lis([-(10**30), 10**30, 0, 10**20, 10**25]) == 4


@pytest.mark.parametrize("n", [1, 2, 10, 500])
def test_strictly_increasing(n):
    assert lis(list(range(n))) == n


@pytest.mark.parametrize("n", [1, 2, 10, 500])
def test_strictly_decreasing(n):
    assert lis(list(range(n, 0, -1))) == 1


def test_descending_blocks_of_ascending_values():
    arr = [block * 10 + i for block in range(9, -1, -1) for i in range(7)]
    assert lis(arr) == 7


def test_ascending_blocks_of_descending_values():
    arr = [block * 10 + i for block in range(8) for i in range(5, 0, -1)]
    assert lis(arr) == 8


def test_tuple_input():
    assert lis((4, 1, 5, 3, 7, 6, 2)) == 3


def test_range_input():
    assert lis(range(20)) == 20


def test_input_is_not_mutated():
    arr = [4, 1, 5, 3, 7, 6, 2]
    lis(arr)
    assert arr == [4, 1, 5, 3, 7, 6, 2]


def test_repeated_calls_are_independent():
    assert lis([1, 2, 3, 4]) == 4
    assert lis([2, 1]) == 1
    assert lis([]) == 0


@pytest.mark.parametrize("n", range(0, 8))
def test_all_permutations_match_brute_force(n):
    for perm in itertools.permutations(range(n)):
        arr = list(perm)
        assert lis(arr) == brute_force_lis(arr), arr


@pytest.mark.parametrize("seed", range(30))
def test_random_unique_sequences_match_brute_force(seed):
    rng = random.Random(seed)
    arr = rng.sample(range(-1000, 1000), rng.randint(8, 12))
    assert lis(arr) == brute_force_lis(arr)
