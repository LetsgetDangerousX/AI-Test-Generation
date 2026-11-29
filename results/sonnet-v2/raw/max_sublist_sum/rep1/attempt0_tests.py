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
        ([5], 5),
        ([-1], 0),
        ([-5], 0),
    ],
)
def test_single_element(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr",
    [
        [-1, -2, -3],
        [-3, -2, -1],
        [-7, -7, -7, -7],
        [0, 0, 0],
        [-1, 0, -1],
    ],
)
def test_no_positive_elements_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3], 6),
        ([2, 2, 2, 2], 8),
        ([0, 1, 0, 2, 0], 3),
    ],
)
def test_all_non_negative_sums_everything(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        # best sublist at the start
        ([5, -10, 3], 5),
        ([3, 4, -1, -2], 7),
        ([10, -1, -1, -1], 10),
        # best sublist at the end
        ([3, -10, 5], 5),
        ([-1, -2, 3, 4], 7),
        ([-1, -1, -1, 10], 10),
        # best sublist in the middle
        ([-3, 2, -3], 2),
        ([-5, 3, 4, -5], 7),
        # bridging a negative element is worthwhile
        ([5, -4, 5], 6),
        ([2, -1, 2, -1, 2], 4),
        ([8, -19, 5, -4, 20], 21),
        # bridging a negative element is not worthwhile
        ([5, -5, 5], 5),
        ([5, -6, 4], 5),
        ([1, -1, 1, -1], 1),
        # restart after a deep negative run
        ([100, -101, 50, 60], 110),
        ([-100, 1, 2], 3),
        # classic example
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
    ],
)
def test_mixed_values(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_sublist_must_be_contiguous():
    assert max_sublist_sum([3, -100, 4]) == 4


def test_very_large_integers_are_exact():
    big = 10**30
    assert max_sublist_sum([big, -1, big]) == 2 * big - 1


def test_input_is_not_mutated():
    arr = [4, -5, 2, 1, -1, 3]
    max_sublist_sum(arr)
    assert arr == [4, -5, 2, 1, -1, 3]


def test_repeated_calls_do_not_share_state():
    assert max_sublist_sum([10, 20]) == 30
    assert max_sublist_sum([1]) == 1
    assert max_sublist_sum([]) == 0


def test_tuple_input():
    assert max_sublist_sum((1, -2, 3, 4)) == 7


def test_long_list():
    assert max_sublist_sum([1, -1] * 10000 + [5, 5]) == 10


@pytest.mark.parametrize("seed", range(30))
def test_matches_brute_force(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-20, 20) for _ in range(rng.randint(0, 25))]
    assert max_sublist_sum(arr) == brute_force(arr)


@pytest.mark.parametrize("bad_input", [None, 5])
def test_non_iterable_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        max_sublist_sum(bad_input)


@pytest.mark.parametrize("bad_input", [["a"], [1, None], [1, "2", 3]])
def test_non_numeric_elements_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        max_sublist_sum(bad_input)
