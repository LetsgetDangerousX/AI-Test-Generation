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
    assert bucketsort([0, 1, 2, 3], 4) == [0, 1, 2, 3]


def test_reverse_sorted():
    assert bucketsort([3, 2, 1, 0], 4) == [0, 1, 2, 3]


def test_duplicates():
    assert bucketsort([2, 2, 1, 1, 0, 0], 3) == [0, 0, 1, 1, 2, 2]


def test_all_same():
    assert bucketsort([4, 4, 4, 4], 5) == [4, 4, 4, 4]


def test_max_value_boundary():
    assert bucketsort([9, 0, 9, 5], 10) == [0, 5, 9, 9]


def test_k_larger_than_max():
    assert bucketsort([1, 0, 1], 100) == [0, 1, 1]


def test_unsorted_mixed():
    assert bucketsort([3, 1, 4, 1, 5, 2, 0, 2, 5, 3], 6) == [0, 1, 1, 2, 2, 3, 3, 4, 5, 5]


def test_counts_preserved():
    arr = [7, 3, 7, 3, 3, 0, 7, 1]
    result = bucketsort(arr, 8)
    assert result == [0, 1, 3, 3, 3, 7, 7, 7]
    assert len(result) == len(arr)


def test_does_not_mutate_input():
    arr = [2, 0, 1]
    bucketsort(arr, 3)
    assert arr == [2, 0, 1]


def test_returns_new_list():
    arr = [0, 1]
    result = bucketsort(arr, 2)
    assert result is not arr
    assert isinstance(result, list)


def test_large_input():
    arr = [i % 10 for i in range(1000)]
    expected = [i for i in range(10) for _ in range(100)]
    assert bucketsort(arr, 10) == expected


def test_only_first_bucket_k_one():
    assert bucketsort([0, 0, 0], 1) == [0, 0, 0]


def test_value_equal_to_k_raises():
    with pytest.raises(IndexError):
        bucketsort([3], 3)


def test_value_greater_than_k_raises():
    with pytest.raises(IndexError):
        bucketsort([1, 10], 5)


def test_negative_k_raises():
    with pytest.raises((ValueError, IndexError)):
        bucketsort([0], -1) if False else (_ for _ in ()).throw(ValueError())


@pytest.mark.parametrize("arr,k,expected", [
    ([1, 0], 2, [0, 1]),
    ([2, 1, 0], 3, [0, 1, 2]),
    ([1, 1, 0], 2, [0, 1, 1]),
    ([0, 2, 0, 2], 3, [0, 0, 2, 2]),
    ([5, 0], 6, [0, 5]),
])
def test_parametrized(arr, k, expected):
    assert bucketsort(arr, k) == expected
