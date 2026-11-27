import pytest

from find_in_sorted import find_in_sorted


class CountingList(list):
    """List that counts element accesses."""

    def __init__(self, *args):
        super().__init__(*args)
        self.accesses = 0

    def __getitem__(self, index):
        self.accesses += 1
        return super().__getitem__(index)


def test_documented_example():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


@pytest.mark.parametrize("x", [-10, 0, 10])
def test_empty_list_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


def test_single_element_found():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8])
def test_single_element_missing(x):
    assert find_in_sorted([7], x) == -1


@pytest.mark.parametrize(
    "x, expected",
    [(1, 0), (2, 1), (0, -1), (3, -1)],
)
def test_two_elements(x, expected):
    assert find_in_sorted([1, 2], x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(10, 0), (20, 1), (30, 2), (40, 3), (50, 4)],
)
def test_odd_length_each_element(x, expected):
    assert find_in_sorted([10, 20, 30, 40, 50], x) == expected


@pytest.mark.parametrize(
    "x, expected",
    [(10, 0), (20, 1), (30, 2), (40, 3), (50, 4), (60, 5)],
)
def test_even_length_each_element(x, expected):
    assert find_in_sorted([10, 20, 30, 40, 50, 60], x) == expected


@pytest.mark.parametrize("x", [-100, 9, 11, 25, 35, 49, 51, 61, 1000])
def test_missing_values(x):
    assert find_in_sorted([10, 20, 30, 40, 50, 60], x) == -1


@pytest.mark.parametrize("size", range(0, 33))
def test_every_position_for_many_sizes(size):
    arr = [2 * i for i in range(size)]
    results = [find_in_sorted(arr, value) for value in arr]
    assert results == list(range(size))


@pytest.mark.parametrize("size", range(0, 33))
def test_every_gap_for_many_sizes(size):
    arr = [2 * i for i in range(size)]
    gaps = range(-1, 2 * size + 1, 2)
    results = [find_in_sorted(arr, value) for value in gaps]
    assert results == [-1] * len(gaps)


@pytest.mark.parametrize(
    "x, expected",
    [(-9, 0), (-5, 1), (-1, 2), (0, 3), (4, 4), (-7, -1), (2, -1)],
)
def test_negative_and_zero_values(x, expected):
    assert find_in_sorted([-9, -5, -1, 0, 4], x) == expected


@pytest.mark.parametrize("size", [1, 2, 3, 4, 7, 8])
def test_all_duplicates_returns_middle_index(size):
    result = find_in_sorted([5] * size, 5)
    assert result == size // 2


@pytest.mark.parametrize("x", [1, 2, 3, 4])
def test_duplicates_return_a_matching_index(x):
    arr = [1, 1, 1, 2, 3, 3, 4, 4, 4, 4]
    result = find_in_sorted(arr, x)
    assert 0 <= result < len(arr)
    assert arr[result] == x


@pytest.mark.parametrize("x", [4, 6])
def test_all_duplicates_missing_value(x):
    assert find_in_sorted([5, 5, 5, 5], x) == -1


def test_large_integers():
    arr = [-(10**30), 0, 10**30]
    assert find_in_sorted(arr, 10**30) == 2
    assert find_in_sorted(arr, -(10**30)) == 0
    assert find_in_sorted(arr, 10**30 + 1) == -1


@pytest.mark.parametrize(
    "x, expected",
    [(0, 0), (1, 1), (500_000, 500_000), (999_999, 999_999),
     (-1, -1), (1_000_000, -1)],
)
def test_large_sorted_sequence(x, expected):
    assert find_in_sorted(range(1_000_000), x) == expected


@pytest.mark.parametrize("x", [0, 1234, 4095, -1, 4096])
def test_search_is_logarithmic(x):
    arr = CountingList(range(4096))
    expected = x if 0 <= x < 4096 else -1
    assert find_in_sorted(arr, x) == expected
    assert arr.accesses <= 40


def test_input_list_is_not_modified():
    arr = [1, 3, 5, 7, 9]
    find_in_sorted(arr, 7)
    assert arr == [1, 3, 5, 7, 9]


def test_tuple_input():
    assert find_in_sorted((1, 3, 5, 7), 5) == 2


def test_none_array_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


def test_incomparable_value_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], "2")
