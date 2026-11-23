import types

import pytest

from kheapsort import kheapsort


def test_returns_generator():
    assert isinstance(kheapsort([1, 2, 3], 1), types.GeneratorType)


def test_example_1():
    assert list(kheapsort([3, 2, 1, 5, 4], 2)) == [1, 2, 3, 4, 5]


def test_example_reversed():
    assert list(kheapsort([5, 4, 3, 2, 1], 4)) == [1, 2, 3, 4, 5]


def test_example_sorted_k0():
    assert list(kheapsort([1, 2, 3, 4, 5], 0)) == [1, 2, 3, 4, 5]


def test_empty():
    assert list(kheapsort([], 0)) == []


def test_empty_with_k():
    assert list(kheapsort([], 3)) == []


def test_single_element():
    assert list(kheapsort([7], 0)) == [7]


def test_single_element_large_k():
    assert list(kheapsort([7], 5)) == [7]


def test_k1_swaps():
    assert list(kheapsort([2, 1, 4, 3, 6, 5], 1)) == [1, 2, 3, 4, 5, 6]


def test_k_larger_than_length():
    assert list(kheapsort([3, 1, 2], 10)) == [1, 2, 3]


def test_k_equals_length():
    assert list(kheapsort([3, 1, 2], 3)) == [1, 2, 3]


def test_k_equals_length_minus_one():
    assert list(kheapsort([3, 2, 1], 2)) == [1, 2, 3]


def test_negative_numbers():
    assert list(kheapsort([-1, -3, -2, 2, 0, 1], 2)) == [-3, -2, -1, 0, 1, 2]


def test_two_elements_swapped():
    assert list(kheapsort([2, 1], 1)) == [1, 2]


def test_max_displacement_k2():
    # 3 is two places from its sorted slot, 1 is two places away
    assert list(kheapsort([3, 4, 1, 2, 5], 2)) == [1, 2, 3, 4, 5]


def test_element_moved_far_right_by_k():
    assert list(kheapsort([2, 3, 4, 1], 3)) == [1, 2, 3, 4]


def test_does_not_mutate_input():
    arr = [3, 2, 1, 5, 4]
    list(kheapsort(arr, 2))
    assert arr == [3, 2, 1, 5, 4]


def test_lazy_first_element():
    gen = kheapsort([2, 1, 3, 4], 1)
    assert next(gen) == 1
    assert next(gen) == 2


def test_output_length_preserved():
    arr = [2, 1, 4, 3, 6, 5, 8, 7, 10, 9]
    assert len(list(kheapsort(arr, 1))) == len(arr)


@pytest.mark.parametrize(
    "arr,k",
    [
        ([1, 2, 3, 4, 5, 6], 0),
        ([1, 3, 2, 4, 6, 5], 1),
        ([4, 3, 2, 1, 5, 6], 3),
        ([2, 1, 3, 5, 4, 6, 8, 7], 1),
        ([10, 20, 30], 2),
        ([3, 1, 2, 6, 4, 5], 2),
    ],
)
def test_parametrized_matches_sorted(arr, k):
    assert list(kheapsort(arr, k)) == sorted(arr)


def test_larger_deterministic():
    # blocks of 3 reversed -> max displacement 2
    arr = []
    for b in range(0, 30, 3):
        arr += [b + 2, b + 1, b]
    assert list(kheapsort(arr, 2)) == list(range(30))
