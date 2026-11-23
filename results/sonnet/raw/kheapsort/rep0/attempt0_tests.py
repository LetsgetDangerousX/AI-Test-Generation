import inspect

import pytest

from kheapsort import kheapsort


@pytest.mark.parametrize(
    "arr,k,expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
        ([2, 1, 4, 3], 1, [1, 2, 3, 4]),
        ([2, 3, 1], 2, [1, 2, 3]),
        ([2, 1], 1, [1, 2]),
        ([1, 3, 2, 4], 1, [1, 2, 3, 4]),
        ([1, 2, 4, 3, 5, 6], 1, [1, 2, 3, 4, 5, 6]),
        ([-1, -3, -2, 0, 2, 1], 1, [-3, -2, -1, 0, 1, 2]),
        ([10, 20, 30, 40], 0, [10, 20, 30, 40]),
    ],
)
def test_sorts(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


def test_empty():
    assert list(kheapsort([], 0)) == []


def test_empty_with_k():
    assert list(kheapsort([], 3)) == []


def test_single():
    assert list(kheapsort([7], 0)) == [7]


def test_single_large_k():
    assert list(kheapsort([7], 5)) == [7]


@pytest.mark.parametrize("k", [4, 5, 10, 100])
def test_k_ge_length(k):
    assert list(kheapsort([4, 1, 3, 5, 2], k)) == [1, 2, 3, 4, 5]


def test_returns_generator():
    assert inspect.isgenerator(kheapsort([2, 1], 1))


def test_input_not_mutated():
    arr = [3, 2, 1, 5, 4]
    list(kheapsort(arr, 2))
    assert arr == [3, 2, 1, 5, 4]


def test_output_length_preserved():
    arr = [2, 1, 4, 3, 6, 5, 8, 7]
    out = list(kheapsort(arr, 1))
    assert len(out) == 8
    assert out == sorted(arr)


def test_first_element_via_next():
    gen = kheapsort([3, 1, 2, 4], 2)
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    assert next(gen) == 4
    with pytest.raises(StopIteration):
        next(gen)


def test_larger_almost_sorted():
    arr = []
    for i in range(0, 40, 3):
        arr.extend([i + 2, i + 1, i])
    expected = sorted(arr)
    assert list(kheapsort(arr, 2)) == expected


def test_reverse_full_displacement():
    arr = list(range(50, 0, -1))
    assert list(kheapsort(arr, 49)) == list(range(1, 51))


def test_shifted_by_k():
    # each element at most 3 places from sorted position
    arr = [4, 5, 6, 1, 2, 3]
    assert list(kheapsort(arr, 3)) == [1, 2, 3, 4, 5, 6]


def test_sorted_input_with_larger_k():
    assert list(kheapsort([1, 2, 3, 4, 5], 3)) == [1, 2, 3, 4, 5]
