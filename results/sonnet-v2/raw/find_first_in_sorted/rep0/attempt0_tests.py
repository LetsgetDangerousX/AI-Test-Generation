import itertools

import pytest

from find_first_in_sorted import find_first_in_sorted


class GuardedList(list):
    """List that fails the test if it is read too many times.

    This stops non-terminating or linear-time searches quickly.
    """

    def __init__(self, items, limit=200):
        super().__init__(items)
        self.limit = limit
        self.reads = 0

    def __getitem__(self, index):
        self.reads += 1
        if self.reads > self.limit:
            raise AssertionError("too many element reads")
        return super().__getitem__(index)


def search(items, x):
    return find_first_in_sorted(GuardedList(items), x)


def test_spec_example():
    assert search([3, 4, 5, 5, 5, 5, 6], 5) == 2


@pytest.mark.parametrize("x", [-1, 0, 1])
def test_empty_list(x):
    assert search([], x) == -1


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([5], 5, 0),
        ([5], 4, -1),
        ([5], 6, -1),
        ([1, 2], 1, 0),
        ([1, 2], 2, 1),
        ([1, 2], 0, -1),
        ([1, 2], 3, -1),
        ([2, 2], 2, 0),
        ([1, 3], 2, -1),
    ],
)
def test_tiny_lists(arr, x, expected):
    assert search(arr, x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(1, 0), (3, 1), (5, 2), (7, 3), (9, 4), (11, 5), (13, 6)],
)
def test_each_position_in_distinct_list(x, expected):
    assert search([1, 3, 5, 7, 9, 11, 13], x) == expected


@pytest.mark.parametrize("x", [0, 2, 4, 6, 8, 10, 12, 14])
def test_missing_values_in_gaps_and_outside(x):
    assert search([1, 3, 5, 7, 9, 11, 13], x) == -1


@pytest.mark.parametrize("length", range(1, 18))
def test_all_equal_returns_zero(length):
    assert search([7] * length, 7) == 0


@pytest.mark.parametrize("length", range(1, 10))
@pytest.mark.parametrize("x", [6, 8])
def test_all_equal_missing_value(length, x):
    assert search([7] * length, x) == -1


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 1, 1, 2, 3], 1, 0),
        ([1, 2, 3, 3, 3], 3, 2),
        ([1, 2, 2, 2, 3], 2, 1),
        ([1, 1, 2, 2, 3, 3], 2, 2),
        ([1, 1, 2, 2, 3, 3], 3, 4),
        ([0, 0, 0, 0, 0, 0, 0, 1], 1, 7),
        ([0, 1, 1, 1, 1, 1, 1, 1], 1, 1),
    ],
)
def test_duplicates_return_lowest_index(arr, x, expected):
    assert search(arr, x) == expected


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([-10, -5, -5, 0, 4], -10, 0),
        ([-10, -5, -5, 0, 4], -5, 1),
        ([-10, -5, -5, 0, 4], 0, 3),
        ([-10, -5, -5, 0, 4], -7, -1),
    ],
)
def test_negative_numbers(arr, x, expected):
    assert search(arr, x) == expected


def test_first_element_equal_to_last_element_wraparound():
    # Index 0 must be accepted without comparing against arr[-1].
    assert search([4, 4, 4], 4) == 0


def test_large_integers_compared_by_value():
    big = 10**30
    arr = [big - 1, int("1" + "0" * 30), int("1" + "0" * 30), big + 1]
    assert search(arr, big) == 1


def test_exhaustive_small_sorted_lists():
    for length in range(0, 8):
        for combo in itertools.combinations_with_replacement(range(5), length):
            arr = list(combo)
            for x in range(-1, 6):
                expected = arr.index(x) if x in arr else -1
                assert search(arr, x) == expected, (arr, x)


def test_input_is_not_modified():
    arr = [1, 2, 2, 3]
    find_first_in_sorted(arr, 2)
    assert arr == [1, 2, 2, 3]


def test_accepts_tuple():
    assert find_first_in_sorted((1, 2, 2, 3), 2) == 1


@pytest.mark.parametrize(
    "x, expected",
    [(0, 0), (1, 1), (50000, 50000), (99999, 99999), (100000, -1), (-1, -1)],
)
def test_large_list_uses_logarithmic_reads(x, expected):
    arr = GuardedList(range(100000), limit=60)
    assert find_first_in_sorted(arr, x) == expected


def test_long_run_of_duplicates_uses_logarithmic_reads():
    arr = GuardedList([1] * 1000 + [2] * 100000 + [3] * 1000, limit=60)
    assert find_first_in_sorted(arr, 2) == 1000


def test_none_array_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted([1, 2, 3], "2")
