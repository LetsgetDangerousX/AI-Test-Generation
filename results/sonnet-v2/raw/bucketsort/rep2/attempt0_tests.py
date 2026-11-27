import random

import pytest

from bucketsort import bucketsort


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 1, 2], 4, [1, 2, 3]),
        ([1, 2, 3, 4], 5, [1, 2, 3, 4]),
        ([4, 3, 2, 1], 5, [1, 2, 3, 4]),
        ([3, 1, 3, 1, 2], 4, [1, 1, 2, 3, 3]),
        ([5, 0, 5, 0, 5], 6, [0, 0, 5, 5, 5]),
        ([9, 4, 7], 10, [4, 7, 9]),
        (
            [3, 11, 2, 9, 1, 5, 9, 0],
            12,
            [0, 1, 2, 3, 5, 9, 9, 11],
        ),
    ],
)
def test_sorts_values(arr, k, expected):
    assert bucketsort(arr, k) == expected


@pytest.mark.parametrize("k", [0, 1, 2, 100])
def test_empty_list_returns_empty_list(k):
    assert bucketsort([], k) == []


@pytest.mark.parametrize(
    "arr, k",
    [
        ([0], 1),
        ([0], 10),
        ([7], 8),
        ([7], 100),
    ],
)
def test_single_element(arr, k):
    assert bucketsort(arr, k) == arr


def test_all_zeros_with_k_one():
    assert bucketsort([0, 0, 0, 0], 1) == [0, 0, 0, 0]


def test_all_same_value():
    assert bucketsort([4, 4, 4], 5) == [4, 4, 4]


def test_includes_both_boundary_values():
    assert bucketsort([9, 0, 9, 0], 10) == [0, 0, 9, 9]


def test_k_much_larger_than_max_value():
    assert bucketsort([2, 0, 1], 1000) == [0, 1, 2]


def test_list_longer_than_k():
    assert bucketsort([1, 0, 1, 0, 1, 0, 1], 2) == [0, 0, 0, 1, 1, 1, 1]


def test_input_is_not_mutated():
    arr = [3, 1, 2, 1]
    bucketsort(arr, 4)
    assert arr == [3, 1, 2, 1]


def test_returns_new_list_even_when_already_sorted():
    arr = [0, 1, 2]
    result = bucketsort(arr, 3)
    assert result == [0, 1, 2]
    assert result is not arr


def test_result_is_list_of_ints():
    result = bucketsort([2, 1, 0], 3)
    assert type(result) is list
    assert all(type(x) is int for x in result)


def test_repeated_calls_do_not_share_state():
    assert bucketsort([2, 2, 1], 3) == [1, 2, 2]
    assert bucketsort([0], 3) == [0]


@pytest.mark.parametrize("seed", range(10))
def test_matches_sorted_on_seeded_random_input(seed):
    rng = random.Random(seed)
    k = rng.randint(1, 50)
    arr = [rng.randrange(k) for _ in range(200)]
    assert bucketsort(arr, k) == sorted(arr)


def test_large_input():
    arr = list(range(1000)) * 3
    arr.reverse()
    expected = [value for value in range(1000) for _ in range(3)]
    assert bucketsort(arr, 1000) == expected


@pytest.mark.parametrize(
    "arr, k",
    [
        ([5], 5),
        ([0, 1, 10], 5),
        ([0], 0),
    ],
)
def test_value_not_below_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        bucketsort(arr, k)


@pytest.mark.parametrize("bad_value", [1.5, "1", None])
def test_non_integer_element_raises_type_error(bad_value):
    with pytest.raises(TypeError):
        bucketsort([bad_value], 3)
