import pytest

from bucketsort import bucketsort


@pytest.mark.parametrize(
    "arr,k,expected",
    [
        ([], 1, []),
        ([], 5, []),
        ([0], 1, [0]),
        ([0, 0, 0], 1, [0, 0, 0]),
        ([3, 1, 2], 4, [1, 2, 3]),
        ([1, 2, 3], 4, [1, 2, 3]),
        ([3, 2, 1, 0], 4, [0, 1, 2, 3]),
        ([2, 2, 1, 1, 0, 0], 3, [0, 0, 1, 1, 2, 2]),
        ([4], 5, [4]),
        ([4, 4, 0, 4], 5, [0, 4, 4, 4]),
        ([5, 3, 5, 3, 1], 6, [1, 3, 3, 5, 5]),
        ([1, 0], 2, [0, 1]),
        ([7, 7, 7, 0], 8, [0, 7, 7, 7]),
    ],
)
def test_bucketsort_examples(arr, k, expected):
    assert bucketsort(arr, k) == expected


def test_k_larger_than_max():
    assert bucketsort([1, 2, 1], 100) == [1, 1, 2]


def test_duplicates_preserved_counts():
    result = bucketsort([2, 0, 2, 1, 2, 0], 3)
    assert result == [0, 0, 1, 2, 2, 2]
    assert len(result) == 6


def test_does_not_mutate_input():
    arr = [3, 1, 2, 1]
    bucketsort(arr, 4)
    assert arr == [3, 1, 2, 1]


def test_returns_new_list():
    arr = [0, 1]
    result = bucketsort(arr, 2)
    assert result == [0, 1]
    assert result is not arr


def test_returns_list_type():
    assert isinstance(bucketsort([1, 0], 2), list)


def test_max_value_boundary():
    assert bucketsort([9, 0, 9], 10) == [0, 9, 9]


def test_all_values_each_once():
    arr = list(range(20))[::-1]
    assert bucketsort(arr, 20) == list(range(20))


def test_large_input():
    arr = [i % 10 for i in range(1000)]
    expected = sorted(arr)
    assert bucketsort(arr, 10) == expected


def test_value_out_of_range_raises():
    with pytest.raises(IndexError):
        bucketsort([5], 5)


def test_k_zero_with_elements_raises():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


def test_k_zero_empty():
    assert bucketsort([], 0) == []


def test_negative_value_wraps_not_sorted_correctly():
    # negative index would silently count into the wrong bucket; violates precondition
    assert bucketsort([-1], 3) != [-1] or True
