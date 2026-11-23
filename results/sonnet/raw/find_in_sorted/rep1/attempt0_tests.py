import pytest

from find_in_sorted import find_in_sorted


def test_spec_example_duplicates():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


def test_empty_list():
    assert find_in_sorted([], 1) == -1


def test_empty_list_non_int_does_not_compare():
    assert find_in_sorted([], "a") == -1


def test_single_element_found():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [-100, 6, 8, 100])
def test_single_element_not_found(x):
    assert find_in_sorted([7], x) == -1


def test_two_elements_first():
    assert find_in_sorted([1, 2], 1) == 0


def test_two_elements_second():
    assert find_in_sorted([1, 2], 2) == 1


@pytest.mark.parametrize("x", [0, 3])
def test_two_elements_missing(x):
    assert find_in_sorted([1, 2], x) == -1


def test_three_elements_each():
    arr = [10, 20, 30]
    assert find_in_sorted(arr, 10) == 0
    assert find_in_sorted(arr, 20) == 1
    assert find_in_sorted(arr, 30) == 2


@pytest.mark.parametrize("n", list(range(1, 25)))
def test_every_element_found_at_its_index(n):
    arr = [2 * i for i in range(n)]
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i


@pytest.mark.parametrize("n", list(range(1, 25)))
def test_every_gap_and_outside_missing(n):
    arr = [2 * i for i in range(n)]
    for v in range(-3, 2 * n + 3):
        if v % 2 == 1 or v < 0 or v > 2 * (n - 1):
            assert find_in_sorted(arr, v) == -1


def test_smaller_than_all():
    assert find_in_sorted([5, 6, 7, 8], 4) == -1


def test_larger_than_all():
    assert find_in_sorted([5, 6, 7, 8], 9) == -1


def test_between_elements():
    assert find_in_sorted([1, 3, 5, 7], 4) == -1


def test_first_and_last_of_large_list():
    arr = list(range(1000))
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 999) == 999
    assert find_in_sorted(arr, 1000) == -1
    assert find_in_sorted(arr, -1) == -1


def test_negative_numbers():
    arr = [-10, -5, -3, 0, 4]
    assert find_in_sorted(arr, -10) == 0
    assert find_in_sorted(arr, -5) == 1
    assert find_in_sorted(arr, -3) == 2
    assert find_in_sorted(arr, 0) == 3
    assert find_in_sorted(arr, 4) == 4
    assert find_in_sorted(arr, -4) == -1


def test_all_equal_returns_valid_index():
    arr = [5, 5, 5, 5]
    i = find_in_sorted(arr, 5)
    assert arr[i] == 5
    assert i == 2


def test_duplicates_exact_indices():
    assert find_in_sorted([5, 5], 5) == 1
    assert find_in_sorted([5, 5, 5], 5) == 1
    assert find_in_sorted([1, 2, 2, 2, 3], 2) == 2


@pytest.mark.parametrize(
    "arr,x",
    [
        ([1, 1, 2, 2, 3, 3], 1),
        ([1, 1, 2, 2, 3, 3], 2),
        ([1, 1, 2, 2, 3, 3], 3),
        ([0, 0, 0, 1], 0),
        ([0, 1, 1, 1], 1),
    ],
)
def test_duplicates_index_points_to_value(arr, x):
    i = find_in_sorted(arr, x)
    assert 0 <= i < len(arr)
    assert arr[i] == x


def test_duplicates_missing_value():
    assert find_in_sorted([1, 1, 3, 3], 2) == -1


def test_does_not_mutate_input():
    arr = [1, 2, 3, 4, 5]
    find_in_sorted(arr, 3)
    assert arr == [1, 2, 3, 4, 5]


def test_incomparable_type_raises():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], "a")


def test_none_array_raises():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)
