import pytest
from bucketsort import bucketsort


def test_empty_list():
    assert bucketsort([], 5) == []


def test_empty_list_k_zero():
    assert bucketsort([], 0) == []


def test_single_element():
    assert bucketsort([3], 5) == [3]


def test_single_zero():
    assert bucketsort([0], 1) == [0]


def test_already_sorted():
    assert bucketsort([0, 1, 2, 3, 4], 5) == [0, 1, 2, 3, 4]


def test_reverse_sorted():
    assert bucketsort([4, 3, 2, 1, 0], 5) == [0, 1, 2, 3, 4]


def test_duplicates_preserved():
    assert bucketsort([2, 2, 1, 1, 0, 0], 3) == [0, 0, 1, 1, 2, 2]


def test_all_same():
    assert bucketsort([3, 3, 3, 3], 4) == [3, 3, 3, 3]


def test_max_value_boundary():
    assert bucketsort([4, 0, 4, 4], 5) == [0, 4, 4, 4]


def test_k_larger_than_max():
    assert bucketsort([1, 0, 1], 100) == [0, 1, 1]


def test_zeros_counted():
    assert bucketsort([0, 0, 0, 1], 2) == [0, 0, 0, 1]


def test_length_preserved():
    arr = [5, 1, 5, 2, 0, 5, 1, 9, 9, 0]
    result = bucketsort(arr, 10)
    assert len(result) == len(arr)
    assert result == [0, 0, 1, 1, 2, 5, 5, 5, 9, 9]


def test_input_not_mutated():
    arr = [3, 1, 2, 1]
    bucketsort(arr, 4)
    assert arr == [3, 1, 2, 1]


def test_returns_new_list():
    arr = [0, 1]
    assert bucketsort(arr, 2) is not arr


def test_k_equals_one():
    assert bucketsort([0, 0, 0], 1) == [0, 0, 0]


def test_mixed_example():
    assert bucketsort([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5], 10) == [1, 1, 2, 3, 3, 4, 5, 5, 5, 6, 9]


def test_result_elements_are_ints():
    result = bucketsort([2, 0, 1], 3)
    assert all(isinstance(x, int) for x in result)


def test_value_out_of_range_raises():
    with pytest.raises(IndexError):
        bucketsort([5], 5)


def test_negative_k_with_elements_raises():
    with pytest.raises((IndexError, ValueError)):
        bucketsort([0], -1)


@pytest.mark.parametrize(
    "arr,k",
    [
        ([1, 0], 2),
        ([2, 1, 0], 3),
        ([0, 2, 0, 2, 1], 3),
        ([7, 7, 0, 3, 3, 1], 8),
    ],
)
def test_matches_sorted(arr, k):
    assert bucketsort(arr, k) == sorted(arr)
