import random

import pytest

from bucketsort import bucketsort


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([], 0, []),
        ([], 1, []),
        ([], 10, []),
        ([0], 1, [0]),
        ([4], 5, [4]),
        ([0, 0, 0], 1, [0, 0, 0]),
        ([1, 0], 2, [0, 1]),
        ([0, 1], 2, [0, 1]),
        ([3, 1, 2, 0], 4, [0, 1, 2, 3]),
        ([0, 1, 2, 3, 4], 5, [0, 1, 2, 3, 4]),
        ([4, 3, 2, 1, 0], 5, [0, 1, 2, 3, 4]),
        ([3, 1, 3, 1, 2], 4, [1, 1, 2, 3, 3]),
        ([5, 5, 5, 5], 6, [5, 5, 5, 5]),
        ([9, 0, 9, 0], 10, [0, 0, 9, 9]),
        ([7, 2, 5], 100, [2, 5, 7]),
        ([3, 11, 2, 9, 1, 3, 5], 12, [1, 2, 3, 3, 5, 9, 11]),
    ],
)
def test_sorts_to_exact_expected_output(arr, k, expected):
    assert bucketsort(arr, k) == expected


def test_includes_both_boundary_values():
    assert bucketsort([19, 10, 0], 20) == [0, 10, 19]


def test_preserves_multiplicity_of_each_value():
    arr = [2, 0, 2, 1, 2, 0]
    assert bucketsort(arr, 3) == [0, 0, 1, 2, 2, 2]


def test_does_not_mutate_input():
    arr = [3, 1, 2, 1]
    bucketsort(arr, 4)
    assert arr == [3, 1, 2, 1]


def test_returns_new_list_even_when_already_sorted():
    arr = [0, 1, 2]
    result = bucketsort(arr, 3)
    assert result == [0, 1, 2]
    assert result is not arr


def test_returns_list_type():
    assert type(bucketsort([1, 0], 2)) is list


def test_repeated_calls_do_not_share_state():
    assert bucketsort([2, 1], 3) == [1, 2]
    assert bucketsort([0], 3) == [0]
    assert bucketsort([], 3) == []


def test_large_input():
    arr = list(range(999, -1, -1)) * 3
    expected = [value for value in range(1000) for _ in range(3)]
    assert bucketsort(arr, 1000) == expected


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_matches_builtin_sorted_on_seeded_random_input(seed):
    rng = random.Random(seed)
    k = rng.randint(1, 50)
    arr = [rng.randrange(k) for _ in range(200)]
    assert bucketsort(arr, k) == sorted(arr)


@pytest.mark.parametrize(
    "arr, k",
    [
        ([0], 0),
        ([1], 1),
        ([5], 5),
        ([0, 1, 10], 5),
    ],
)
def test_value_at_or_above_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        bucketsort(arr, k)


@pytest.mark.parametrize("bad_value", [1.5, 1.0, "1", None])
def test_non_integer_element_raises_type_error(bad_value):
    with pytest.raises(TypeError):
        bucketsort([0, bad_value], 3)
