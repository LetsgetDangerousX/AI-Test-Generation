import itertools

import pytest

from find_in_sorted import find_in_sorted


def test_spec_example():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


@pytest.mark.parametrize("x", [-1, 0, 1, 100])
def test_empty_list_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([5], 5, 0),
        ([5], 4, -1),
        ([5], 6, -1),
        ([1, 3], 1, 0),
        ([1, 3], 3, 1),
        ([1, 3], 0, -1),
        ([1, 3], 2, -1),
        ([1, 3], 4, -1),
        ([1, 3, 5], 1, 0),
        ([1, 3, 5], 3, 1),
        ([1, 3, 5], 5, 2),
        ([1, 3, 5], 0, -1),
        ([1, 3, 5], 2, -1),
        ([1, 3, 5], 4, -1),
        ([1, 3, 5], 6, -1),
        ([1, 3, 5, 7], 1, 0),
        ([1, 3, 5, 7], 3, 1),
        ([1, 3, 5, 7], 5, 2),
        ([1, 3, 5, 7], 7, 3),
        ([1, 3, 5, 7], 8, -1),
    ],
)
def test_small_lists(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(-10, 0), (-5, 1), (0, 2), (5, 3), (10, 4), (-11, -1), (1, -1), (11, -1)],
)
def test_negative_and_zero_values(x, expected):
    assert find_in_sorted([-10, -5, 0, 5, 10], x) == expected


@pytest.mark.parametrize("size", range(1, 34))
def test_every_present_element_is_found(size):
    arr = list(range(0, size * 2, 2))
    for index, value in enumerate(arr):
        assert find_in_sorted(arr, value) == index


@pytest.mark.parametrize("size", range(1, 34))
def test_every_absent_value_returns_minus_one(size):
    arr = list(range(0, size * 2, 2))
    for value in range(-1, size * 2 + 1, 2):
        assert find_in_sorted(arr, value) == -1


@pytest.mark.parametrize(
    "arr, x",
    [
        ([2, 2], 2),
        ([2, 2, 2, 2, 2], 2),
        ([1, 1, 2, 3], 1),
        ([1, 2, 3, 3], 3),
        ([1, 2, 2, 2, 3, 4, 5, 6], 2),
    ],
)
def test_duplicates_return_a_matching_index(arr, x):
    result = find_in_sorted(arr, x)
    assert 0 <= result < len(arr)
    assert arr[result] == x


@pytest.mark.parametrize("x", [0, 2, 4])
def test_absent_value_among_duplicates(x):
    assert find_in_sorted([1, 1, 1, 3, 3, 3], x) == -1


def test_all_small_sorted_lists_with_duplicates():
    for size in range(7):
        for combo in itertools.combinations_with_replacement(range(5), size):
            arr = list(combo)
            for x in range(-1, 6):
                result = find_in_sorted(arr, x)
                if x in arr:
                    assert 0 <= result < len(arr)
                    assert arr[result] == x
                else:
                    assert result == -1


@pytest.mark.parametrize(
    "x, expected",
    [
        (0, 0),
        (1, 1),
        (49999, 49999),
        (99998, 99998),
        (99999, 99999),
        (-1, -1),
        (100000, -1),
    ],
)
def test_large_list(x, expected):
    arr = list(range(100000))
    assert find_in_sorted(arr, x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(-(10**30), 0), (0, 1), (10**30, 2), (10**30 + 1, -1)],
)
def test_very_large_integers(x, expected):
    assert find_in_sorted([-(10**30), 0, 10**30], x) == expected


def test_input_list_is_not_modified():
    arr = [1, 2, 4, 8, 16]
    find_in_sorted(arr, 8)
    find_in_sorted(arr, 3)
    assert arr == [1, 2, 4, 8, 16]


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], "2")


def test_none_instead_of_list_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)
