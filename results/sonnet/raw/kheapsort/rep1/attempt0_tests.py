import inspect

import pytest

from kheapsort import kheapsort


@pytest.mark.parametrize(
    "arr,k,expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
        ([], 0, []),
        ([], 3, []),
        ([7], 0, [7]),
        ([7], 1, [7]),
        ([2, 1], 1, [1, 2]),
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        ([2, 3, 1], 2, [1, 2, 3]),
        ([-1, -3, -2, 0], 2, [-3, -2, -1, 0]),
        ([3, 1, 2], 10, [1, 2, 3]),
        ([1, 2, 3], 3, [1, 2, 3]),
        ([1, 2, 3], 2, [1, 2, 3]),
        ([10, 20, 15, 30, 25, 40], 1, [10, 15, 20, 25, 30, 40]),
        ([4, 5, 6, 1, 2, 3][::-1], 5, [1, 2, 3, 4, 5, 6]),
        ([0, -5, 5], 1, [-5, 0, 5]),
    ],
)
def test_sorted_output(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


def test_returns_generator():
    g = kheapsort([2, 1, 3], 1)
    assert inspect.isgenerator(g)


def test_lazy_first_element():
    g = kheapsort([2, 1, 4, 3], 1)
    assert next(g) == 1
    assert next(g) == 2
    assert next(g) == 3
    assert next(g) == 4
    with pytest.raises(StopIteration):
        next(g)


def test_input_not_mutated():
    arr = [3, 2, 1, 5, 4]
    list(kheapsort(arr, 2))
    assert arr == [3, 2, 1, 5, 4]


def test_k_zero_preserves_order_of_sorted_input():
    arr = list(range(20))
    assert list(kheapsort(arr, 0)) == arr


def test_output_length_matches_input():
    arr = [2, 1, 4, 3, 6, 5, 8, 7]
    assert len(list(kheapsort(arr, 1))) == len(arr)


def test_large_reverse_with_full_k():
    arr = list(range(200, 0, -1))
    assert list(kheapsort(arr, 199)) == list(range(1, 201))


def test_large_adjacent_swaps():
    arr = []
    for i in range(0, 200, 2):
        arr.extend([i + 1, i])
    assert list(kheapsort(arr, 1)) == list(range(200))


def test_displacement_exactly_k():
    # 1 sits at index 3, sorted index 0 -> displacement 3
    assert list(kheapsort([2, 3, 4, 1], 3)) == [1, 2, 3, 4]
    # 4 at index 0, sorted index 3
    assert list(kheapsort([4, 1, 2, 3], 3)) == [1, 2, 3, 4]


def test_last_elements_flushed_from_heap():
    assert list(kheapsort([1, 3, 2, 5, 4, 6], 1)) == [1, 2, 3, 4, 5, 6]


def test_seeded_windowed_shuffle():
    import random

    rnd = random.Random(1234)
    base = list(range(0, 120, 3))
    arr = []
    for i in range(0, len(base), 3):
        chunk = base[i:i + 3]
        rnd.shuffle(chunk)
        arr.extend(chunk)
    # chunks of 3 -> displacement at most 2
    assert list(kheapsort(arr, 2)) == base
