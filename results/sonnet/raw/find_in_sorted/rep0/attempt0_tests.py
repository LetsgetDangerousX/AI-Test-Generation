import pytest

from find_in_sorted import find_in_sorted


def test_spec_example_with_duplicates():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


def test_empty_list():
    assert find_in_sorted([], 1) == -1


@pytest.mark.parametrize("x,expected", [(1, 0), (0, -1), (2, -1)])
def test_single_element(x, expected):
    assert find_in_sorted([1], x) == expected


@pytest.mark.parametrize("x,expected", [(1, 0), (2, 1), (0, -1), (3, -1)])
def test_two_elements(x, expected):
    assert find_in_sorted([1, 2], x) == expected


@pytest.mark.parametrize("x,expected", [(1, 0), (2, 1), (3, 2), (0, -1), (4, -1)])
def test_three_elements(x, expected):
    assert find_in_sorted([1, 2, 3], x) == expected


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 7, 8, 16, 17, 33])
def test_every_element_found_at_its_index(n):
    arr = list(range(10, 10 + n))
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8, 17])
def test_every_gap_not_found(n):
    arr = [2 * i for i in range(n)]
    for x in range(-1, 2 * n + 1, 2):
        assert find_in_sorted(arr, x) == -1


def test_first_and_last_elements():
    arr = [1, 3, 5, 7, 9, 11]
    assert find_in_sorted(arr, 1) == 0
    assert find_in_sorted(arr, 11) == 5


def test_smaller_than_all_and_larger_than_all():
    arr = [5, 6, 7, 8]
    assert find_in_sorted(arr, 4) == -1
    assert find_in_sorted(arr, 9) == -1


def test_negative_numbers():
    arr = [-10, -5, -3, 0, 2, 4]
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i
    assert find_in_sorted(arr, -4) == -1
    assert find_in_sorted(arr, -11) == -1


def test_all_same_values():
    assert find_in_sorted([7] * 5, 7) == 2
    assert find_in_sorted([7] * 5, 6) == -1
    assert find_in_sorted([7] * 5, 8) == -1


@pytest.mark.parametrize(
    "arr,x",
    [
        ([1, 2, 2, 2, 3], 2),
        ([1, 1, 1, 2, 3], 1),
        ([1, 2, 3, 3, 3], 3),
        ([0, 0, 1, 1, 2, 2], 1),
    ],
)
def test_duplicates_returns_valid_index(arr, x):
    idx = find_in_sorted(arr, x)
    assert 0 <= idx < len(arr)
    assert arr[idx] == x


def test_does_not_mutate_input():
    arr = [1, 2, 3, 4, 5]
    find_in_sorted(arr, 3)
    assert arr == [1, 2, 3, 4, 5]


def test_large_list():
    arr = list(range(0, 20000, 2))
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 19998) == 9999
    assert find_in_sorted(arr, 10000) == 5000
    assert find_in_sorted(arr, 10001) == -1
    assert find_in_sorted(arr, -2) == -1
    assert find_in_sorted(arr, 20000) == -1


def test_none_input_raises():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


def test_incomparable_value_raises():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], "a")
