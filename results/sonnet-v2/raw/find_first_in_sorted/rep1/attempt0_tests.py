import itertools

import pytest

from find_first_in_sorted import find_first_in_sorted


class GuardedList(list):
    """List that counts element reads and fails if there are too many.

    This turns a non-terminating search into a quick test failure.
    """

    def __init__(self, items, limit=500):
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


def test_specification_example():
    assert search([3, 4, 5, 5, 5, 5, 6], 5) == 2


def test_plain_list_input():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


@pytest.mark.parametrize("x", [-1, 0, 5])
def test_empty_list(x):
    assert search([], x) == -1


@pytest.mark.parametrize(
    "x, expected",
    [(4, -1), (5, 0), (6, -1)],
)
def test_single_element(x, expected):
    assert search([5], x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(0, -1), (1, 0), (2, -1), (3, 1), (4, -1)],
)
def test_two_distinct_elements(x, expected):
    assert search([1, 3], x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(1, 0), (3, 1), (5, 2), (7, 3), (9, 4)],
)
def test_each_distinct_element_found(x, expected):
    assert search([1, 3, 5, 7, 9], x) == expected


@pytest.mark.parametrize("x", [0, 2, 4, 6, 8, 10])
def test_missing_values_in_odd_length_list(x):
    assert search([1, 3, 5, 7, 9], x) == -1


@pytest.mark.parametrize("x", [0, 2, 4, 6, 8, 10, 12])
def test_missing_values_in_even_length_list(x):
    assert search([1, 3, 5, 7, 9, 11], x) == -1


@pytest.mark.parametrize("length", range(1, 17))
def test_all_equal_elements_returns_zero(length):
    assert search([7] * length, 7) == 0


@pytest.mark.parametrize("x", [6, 8])
def test_all_equal_elements_missing_value(x):
    assert search([7] * 6, x) == -1


@pytest.mark.parametrize(
    "items, x, expected",
    [
        ([1, 1, 2, 3], 1, 0),
        ([1, 2, 2, 3], 2, 1),
        ([1, 2, 3, 3], 3, 2),
        ([1, 2, 2, 2, 2, 2, 2], 2, 1),
        ([1, 1, 1, 1, 1, 1, 2], 2, 6),
        ([2, 2, 2, 2, 2, 3, 3], 3, 5),
        ([1, 1, 4, 4, 4, 9, 9, 9, 9], 4, 2),
        ([1, 1, 4, 4, 4, 9, 9, 9, 9], 9, 5),
    ],
)
def test_first_of_duplicates(items, x, expected):
    assert search(items, x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(-10, 0), (-3, 1), (0, 3), (8, 4), (-11, -1), (-1, -1), (9, -1)],
)
def test_negative_and_zero_values(x, expected):
    assert search([-10, -3, -3, 0, 8], x) == expected


def test_large_integer_values_compared_by_equality():
    big = 10**30
    items = [-big, int("1000"), int("1000"), big]
    assert search(items, int("1000")) == 1
    assert search(items, 10**30) == 3


def test_exhaustive_small_sorted_lists():
    for length in range(0, 8):
        for combo in itertools.combinations_with_replacement(range(5), length):
            items = list(combo)
            for x in range(-1, 6):
                expected = items.index(x) if x in items else -1
                assert search(items, x) == expected, (items, x)


def test_input_list_is_not_modified():
    items = [1, 2, 2, 3]
    find_first_in_sorted(items, 2)
    assert items == [1, 2, 2, 3]


def test_tuple_input():
    assert find_first_in_sorted((1, 2, 2, 3), 2) == 1


@pytest.mark.parametrize(
    "x, expected",
    [(0, 0), (1, 1), (4999, 4999), (9999, 9999), (10000, -1), (-1, -1)],
)
def test_search_is_logarithmic_on_distinct_values(x, expected):
    items = GuardedList(range(10000), limit=60)
    assert find_first_in_sorted(items, x) == expected


def test_search_is_logarithmic_with_many_duplicates():
    items = GuardedList([0] * 10 + [1] * 10000, limit=60)
    assert find_first_in_sorted(items, 1) == 10


def test_none_instead_of_list_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted(None, 1)


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_first_in_sorted([1, 2, 3], "a")
