import pytest

from find_in_sorted import find_in_sorted


def test_spec_example():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


def test_empty_list():
    assert find_in_sorted([], 1) == -1


def test_single_element_found():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, 0, -7])
def test_single_element_not_found(x):
    assert find_in_sorted([7], x) == -1


def test_two_elements_first():
    assert find_in_sorted([1, 2], 1) == 0


def test_two_elements_second():
    assert find_in_sorted([1, 2], 2) == 1


@pytest.mark.parametrize("x", [0, 3, 1.5])
def test_two_elements_missing(x):
    assert find_in_sorted([1, 2], x) == -1


def test_three_elements_middle():
    assert find_in_sorted([1, 2, 3], 2) == 1


@pytest.mark.parametrize("n", range(1, 21))
def test_every_element_found_at_its_index_unique(n):
    arr = [i * 3 for i in range(n)]
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i


@pytest.mark.parametrize("n", range(0, 21))
def test_missing_values_return_minus_one(n):
    arr = [i * 3 for i in range(n)]
    # below, above, and all gaps between elements
    assert find_in_sorted(arr, -1) == -1
    assert find_in_sorted(arr, 3 * n) == -1
    for v in range(0, 3 * n):
        if v % 3 != 0:
            assert find_in_sorted(arr, v) == -1


def test_first_and_last_elements_large():
    arr = list(range(0, 2000, 2))
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 1998) == 999
    assert find_in_sorted(arr, 1000) == 500
    assert find_in_sorted(arr, 1999) == -1
    assert find_in_sorted(arr, -2) == -1
    assert find_in_sorted(arr, 2000) == -1


def test_negative_numbers():
    arr = [-10, -5, -3, 0, 4]
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i
    assert find_in_sorted(arr, -4) == -1
    assert find_in_sorted(arr, -11) == -1


@pytest.mark.parametrize(
    "arr,x",
    [
        ([3, 4, 5, 5, 5, 5, 6], 5),
        ([1, 1, 1, 1], 1),
        ([1, 1, 2, 2, 2, 3, 3], 2),
        ([1, 1, 2, 2, 2, 3, 3], 1),
        ([1, 1, 2, 2, 2, 3, 3], 3),
        ([5, 5], 5),
        ([0, 0, 0], 0),
    ],
)
def test_duplicates_return_valid_index(arr, x):
    i = find_in_sorted(arr, x)
    assert 0 <= i < len(arr)
    assert arr[i] == x


def test_duplicates_missing():
    assert find_in_sorted([1, 1, 3, 3], 2) == -1
    assert find_in_sorted([2, 2, 2], 1) == -1
    assert find_in_sorted([2, 2, 2], 3) == -1


def test_does_not_mutate_input():
    arr = [1, 2, 3, 4, 5]
    find_in_sorted(arr, 3)
    assert arr == [1, 2, 3, 4, 5]


def test_zero_found_and_not_confused_with_minus_one():
    assert find_in_sorted([0, 1, 2], 0) == 0
    assert find_in_sorted([-1, 0, 1], -1) == 0


def test_none_list_raises():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


def test_incomparable_value_raises():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], "a")
