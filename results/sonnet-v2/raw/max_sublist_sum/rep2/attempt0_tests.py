import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    return max(
        sum(arr[i:j])
        for i in range(len(arr) + 1)
        for j in range(i, len(arr) + 1)
    )


def test_docstring_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([0], 0),
        ([1], 1),
        ([7], 7),
        ([-1], 0),
        ([-100], 0),
    ],
)
def test_single_element(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr",
    [
        [-1, -2, -3],
        [-3, -2, -1],
        [-5, -5, -5, -5],
        [0, -1, 0, -1],
        [0, 0, 0],
    ],
)
def test_no_positive_elements_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3], 6),
        ([5, 5, 5, 5], 20),
        ([0, 2, 0, 3, 0], 5),
    ],
)
def test_non_negative_list_sums_everything(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        # best sublist at the start
        ([10, -1, -1, -1], 10),
        ([4, 5, -20, 1], 9),
        # best sublist at the end
        ([-1, -1, -1, 10], 10),
        ([1, -20, 4, 5], 9),
        # best sublist in the middle
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
        ([-5, 3, 4, -5], 7),
        ([8, -19, 5, -4, 20], 21),
    ],
)
def test_position_of_best_sublist(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        # worth bridging a negative gap
        ([5, -1, 5], 9),
        ([3, -2, 4], 5),
        ([2, -1, 2, -1, 2], 4),
        # not worth bridging a negative gap
        ([5, -10, 5], 5),
        ([100, -101, 1], 100),
        ([1, -101, 100], 100),
        # gap exactly cancels the running sum
        ([3, -3, 4], 4),
        ([4, -4, 3], 4),
        ([1, -1, 1, -1, 1], 1),
    ],
)
def test_negative_gaps(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_sublist_must_be_contiguous():
    assert max_sublist_sum([6, -7, 6, -7, 6]) == 6


def test_running_sum_resets_after_dropping_below_zero():
    assert max_sublist_sum([2, -8, 3, 4]) == 7


def test_large_integers_are_exact():
    big = 10**30
    assert max_sublist_sum([big, -1, big]) == 2 * big - 1


def test_input_is_not_mutated():
    arr = [4, -5, 2, 1, -1, 3]
    max_sublist_sum(arr)
    assert arr == [4, -5, 2, 1, -1, 3]


def test_repeated_calls_are_independent():
    assert max_sublist_sum([50, 50]) == 100
    assert max_sublist_sum([1]) == 1
    assert max_sublist_sum([]) == 0


def test_long_input():
    assert max_sublist_sum([1] * 100_000) == 100_000


def test_long_alternating_input():
    assert max_sublist_sum([2, -1] * 50_000) == 50_001


@pytest.mark.parametrize("seed", range(30))
def test_matches_brute_force(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
    assert max_sublist_sum(arr) == brute_force(arr)


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        max_sublist_sum(bad_input)


@pytest.mark.parametrize("bad_input", [["a"], [1, None], [1, "2", 3]])
def test_non_numeric_elements_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        max_sublist_sum(bad_input)
