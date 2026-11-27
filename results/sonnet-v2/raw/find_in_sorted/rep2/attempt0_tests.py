import pytest

from find_in_sorted import find_in_sorted


def test_spec_example():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


@pytest.mark.parametrize("x", [-10, 0, 1, 100])
def test_empty_list_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


def test_single_element_found():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8])
def test_single_element_missing(x):
    assert find_in_sorted([7], x) == -1


@pytest.mark.parametrize("x, expected", [(1, 0), (2, 1), (0, -1), (3, -1)])
def test_two_elements(x, expected):
    assert find_in_sorted([1, 2], x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(10, 0), (20, 1), (30, 2), (40, 3), (50, 4)],
)
def test_odd_length_each_element_found(x, expected):
    assert find_in_sorted([10, 20, 30, 40, 50], x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(10, 0), (20, 1), (30, 2), (40, 3), (50, 4), (60, 5)],
)
def test_even_length_each_element_found(x, expected):
    assert find_in_sorted([10, 20, 30, 40, 50, 60], x) == expected


@pytest.mark.parametrize("x", [5, 15, 25, 35, 45, 55, 65])
def test_missing_values_in_every_gap(x):
    assert find_in_sorted([10, 20, 30, 40, 50, 60], x) == -1


@pytest.mark.parametrize("x", [-(10**18), 10**18])
def test_far_out_of_range_values(x):
    assert find_in_sorted([1, 2, 3, 4, 5], x) == -1


@pytest.mark.parametrize(
    "x, expected",
    [(-50, 0), (-7, 1), (0, 2), (8, 3), (-51, -1), (-1, -1), (9, -1)],
)
def test_negative_and_zero_values(x, expected):
    assert find_in_sorted([-50, -7, 0, 8], x) == expected


def test_very_large_integers():
    arr = [-(10**30), 0, 10**30, 10**30 + 1]
    assert find_in_sorted(arr, 10**30 + 1) == 3
    assert find_in_sorted(arr, -(10**30)) == 0
    assert find_in_sorted(arr, 10**30 - 1) == -1


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5, 8])
def test_all_equal_elements_found(length):
    arr = [4] * length
    assert find_in_sorted(arr, 4) == length // 2


@pytest.mark.parametrize("x", [3, 5])
def test_all_equal_elements_missing(x):
    assert find_in_sorted([4] * 6, x) == -1


@pytest.mark.parametrize("x", [1, 2, 3])
def test_duplicates_return_a_matching_index(x):
    arr = [1, 1, 1, 2, 3, 3, 3, 3]
    index = find_in_sorted(arr, x)
    assert 0 <= index < len(arr)
    assert arr[index] == x


@pytest.mark.parametrize("size", range(0, 18))
def test_exhaustive_present_values(size):
    arr = [2 * i for i in range(size)]
    results = [find_in_sorted(arr, value) for value in arr]
    assert results == list(range(size))


@pytest.mark.parametrize("size", range(0, 18))
def test_exhaustive_absent_values(size):
    arr = [2 * i for i in range(size)]
    missing = [2 * i - 1 for i in range(size + 1)]
    results = [find_in_sorted(arr, value) for value in missing]
    assert results == [-1] * (size + 1)


@pytest.mark.parametrize(
    "x, expected",
    [(0, 0), (1, 1), (4999, 4999), (9998, 9998), (9999, 9999), (10000, -1), (-1, -1)],
)
def test_large_list(x, expected):
    assert find_in_sorted(list(range(10000)), x) == expected


class CountingList(list):
    def __init__(self, items):
        super().__init__(items)
        self.accesses = 0

    def __getitem__(self, index):
        self.accesses += 1
        return super().__getitem__(index)


@pytest.mark.parametrize("x", [-1, 0, 511, 1023, 1024])
def test_search_is_logarithmic(x):
    arr = CountingList(range(1024))
    expected = x if 0 <= x < 1024 else -1
    assert find_in_sorted(arr, x) == expected
    # At most 11 probes, each reading the element at most three times.
    assert arr.accesses <= 33


def test_input_is_not_modified():
    arr = [1, 3, 5, 7, 9]
    find_in_sorted(arr, 7)
    find_in_sorted(arr, 2)
    assert arr == [1, 3, 5, 7, 9]


def test_tuple_input():
    assert find_in_sorted((1, 3, 5, 7), 5) == 2


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], "2")


def test_none_array_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)
