import random

import pytest

from bucketsort import bucketsort


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 1, 2], 4, [1, 2, 3]),
        ([5, 3, 0, 4, 1, 2], 6, [0, 1, 2, 3, 4, 5]),
        ([0, 1, 2, 3, 4], 5, [0, 1, 2, 3, 4]),
        ([4, 3, 2, 1, 0], 5, [0, 1, 2, 3, 4]),
        ([3, 1, 3, 0, 1, 3], 4, [0, 1, 1, 3, 3, 3]),
        ([9, 2, 7, 2], 10, [2, 2, 7, 9]),
        ([1, 0, 1, 0, 1], 2, [0, 0, 1, 1, 1]),
    ],
)
def test_sorts_values(arr, k, expected):
    assert bucketsort(arr, k) == expected


@pytest.mark.parametrize("k", [0, 1, 10])
def test_empty_list(k):
    assert bucketsort([], k) == []


@pytest.mark.parametrize(
    "arr, k",
    [
        ([0], 1),
        ([0], 10),
        ([5], 10),
        ([9], 10),
    ],
)
def test_single_element(arr, k):
    assert bucketsort(arr, k) == arr


def test_all_zeros_with_k_one():
    assert bucketsort([0, 0, 0, 0], 1) == [0, 0, 0, 0]


def test_all_same_maximum_value():
    assert bucketsort([6, 6, 6], 7) == [6, 6, 6]


def test_both_boundary_values():
    assert bucketsort([99, 0, 99, 0], 100) == [0, 0, 99, 99]


def test_k_much_larger_than_values_adds_no_elements():
    assert bucketsort([2, 1], 1000) == [1, 2]


def test_large_duplicate_counts():
    arr = [2, 0, 1] * 1000
    assert bucketsort(arr, 3) == [0] * 1000 + [1] * 1000 + [2] * 1000


def test_does_not_mutate_input():
    arr = [3, 1, 2, 1]
    bucketsort(arr, 4)
    assert arr == [3, 1, 2, 1]


def test_returns_new_list_even_when_already_sorted():
    arr = [0, 1, 2]
    result = bucketsort(arr, 3)
    assert isinstance(result, list)
    assert result is not arr


def test_repeated_calls_are_independent():
    assert bucketsort([2, 2, 1], 3) == [1, 2, 2]
    assert bucketsort([0], 3) == [0]


@pytest.mark.parametrize("seed", range(10))
def test_matches_builtin_sorted_on_seeded_random_input(seed):
    rng = random.Random(seed)
    k = rng.randint(1, 50)
    arr = [rng.randrange(k) for _ in range(rng.randint(0, 200))]
    assert bucketsort(arr, k) == sorted(arr)


@pytest.mark.parametrize(
    "arr, k",
    [
        ([3], 3),
        ([0, 10], 5),
        ([0], 0),
    ],
)
def test_value_not_below_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        bucketsort(arr, k)


@pytest.mark.parametrize("bad_value", [1.0, "1", None])
def test_non_integer_element_raises_type_error(bad_value):
    with pytest.raises(TypeError):
        bucketsort([bad_value], 3)
