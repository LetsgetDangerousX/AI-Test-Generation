from itertools import combinations_with_replacement

import pytest

from find_first_in_sorted import find_first_in_sorted


class GuardedList(list):
    """List that fails fast on non-logarithmic or non-terminating searches."""

    def __init__(self, items):
        super().__init__(items)
        self.reads = 0
        self.limit = 4 * (len(self).bit_length() + 1)

    def __getitem__(self, index):
        self.reads += 1
        if self.reads > self.limit:
            raise AssertionError("too many element reads in binary search")
        return super().__getitem__(index)


def search(items, x):
    return find_first_in_sorted(GuardedList(items), x)


def test_specification_example():
    assert search([3, 4, 5, 5, 5, 5, 6], 5) == 2


@pytest.mark.parametrize("x", [-1, 0, 1])
def test_empty_list(x):
    assert search([], x) == -1


@pytest.mark.parametrize(
    "x, expected",
    [(4, -1), (5, 0), (6, -1)],
)
def test_single_element(x, expected):
    assert search([5], x) == expected


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2], 1, 0),
        ([1, 2], 2, 1),
        ([1, 1], 1, 0),
        ([1, 2], 0, -1),
        ([1, 2], 3, -1),
        ([1, 3], 2, -1),
    ],
)
def test_two_elements(arr, x, expected):
    assert search(arr, x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(10, 0), (20, 1), (30, 2), (40, 3), (50, 4), (60, 5), (70, 6)],
)
def test_each_distinct_element(x, expected):
    assert search([10, 20, 30, 40, 50, 60, 70], x) == expected


@pytest.mark.parametrize("x", [5, 15, 25, 35, 45, 55, 65, 75])
def test_absent_values_between_and_outside(x):
    assert search([10, 20, 30, 40, 50, 60, 70], x) == -1


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 8, 9, 16, 17])
def test_all_equal_returns_zero(length):
    assert search([7] * length, 7) == 0


@pytest.mark.parametrize("x", [6, 8])
def test_all_equal_absent(x):
    assert search([7] * 9, x) == -1


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 1, 1, 2, 3], 1, 0),
        ([1, 2, 3, 3, 3], 3, 2),
        ([1, 2, 2, 2, 3], 2, 1),
        ([1, 2, 2, 2, 2, 2, 2, 2], 2, 1),
        ([1, 1, 1, 1, 1, 1, 1, 2], 2, 7),
        ([1, 1, 2, 2, 3, 3, 4, 4], 4, 6),
    ],
)
def test_duplicates_return_lowest_index(arr, x, expected):
    assert search(arr, x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(-10, 0), (-5, 1), (0, 3), (5, 4), (-7, -1), (-11, -1), (6, -1)],
)
def test_negative_values(x, expected):
    assert search([-10, -5, -5, 0, 5], x) == expected


def test_first_element_not_confused_with_equal_last_element():
    assert search([2, 2, 2], 2) == 0


def test_very_large_integers():
    big = 10**30
    assert search([-big, 0, big, big + 1], big) == 2


def test_equal_but_distinct_integer_objects():
    arr = [int("1000"), int("2000"), int("2000"), int("3000")]
    assert search(arr, int("2000")) == 1


@pytest.mark.parametrize(
    "x, expected",
    [(0, 0), (1, 2), (4999, 9998), (9999, 19998), (10000, -1), (-1, -1)],
)
def test_large_list_is_searched_logarithmically(x, expected):
    arr = [i // 2 for i in range(20000)]
    assert search(arr, x) == expected


def test_large_run_of_duplicates_is_searched_logarithmically():
    arr = [0] + [1] * 100000 + [2]
    assert search(arr, 1) == 1


@pytest.mark.parametrize("length", range(0, 8))
def test_exhaustive_small_sorted_lists(length):
    for combo in combinations_with_replacement([0, 2, 4, 6], length):
        arr = list(combo)
        for x in range(-1, 8):
            expected = arr.index(x) if x in arr else -1
            assert search(arr, x) == expected, (arr, x)


def test_input_is_not_modified():
    arr = [1, 2, 2, 3]
    find_first_in_sorted(arr, 2)
    assert arr == [1, 2, 2, 3]


def test_accepts_tuple():
    assert find_first_in_sorted((1, 2, 2, 3), 2) == 1


def test_none_as_array_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


def test_incomparable_target_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted([1, 2, 3], "2")
