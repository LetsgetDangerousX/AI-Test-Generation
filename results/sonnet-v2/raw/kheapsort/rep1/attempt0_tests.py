import inspect
import random

import pytest

from kheapsort import kheapsort


def _block_shuffled(n, k, seed):
    """Return unique ints where no element is more than k places from home."""
    rng = random.Random(seed)
    values = [3 * i - n for i in range(n)]
    result = []
    for start in range(0, n, k + 1):
        block = values[start:start + k + 1]
        rng.shuffle(block)
        result.extend(block)
    return result


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
    ],
)
def test_specification_examples(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize("k", [0, 1, 5])
def test_empty_list(k):
    assert list(kheapsort([], k)) == []


@pytest.mark.parametrize("k", [0, 1, 5])
def test_single_element(k):
    assert list(kheapsort([42], k)) == [42]


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([2, 1], 1, [1, 2]),
        ([1, 2], 1, [1, 2]),
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        ([1, 3, 2, 4, 6, 5, 7], 1, [1, 2, 3, 4, 5, 6, 7]),
        ([3, 1, 2], 2, [1, 2, 3]),
        ([2, 3, 1], 2, [1, 2, 3]),
    ],
)
def test_small_inputs_with_tight_k(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([2, 3, 4, 1, 5, 6], 3, [1, 2, 3, 4, 5, 6]),
        ([4, 1, 2, 3, 5, 6], 3, [1, 2, 3, 4, 5, 6]),
        ([1, 2, 4, 5, 6, 3], 3, [1, 2, 3, 4, 5, 6]),
        ([1, 2, 6, 3, 4, 5], 3, [1, 2, 3, 4, 5, 6]),
        ([6, 2, 3, 4, 5, 1], 5, [1, 2, 3, 4, 5, 6]),
    ],
)
def test_element_displaced_exactly_k(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize("k", [2, 3, 4, 5, 6, 100])
def test_k_larger_than_needed_up_to_beyond_length(k):
    assert list(kheapsort([3, 2, 1, 5, 4], k)) == [1, 2, 3, 4, 5]


def test_sorted_input_with_positive_k():
    assert list(kheapsort([10, 20, 30, 40], 2)) == [10, 20, 30, 40]


def test_negative_and_zero_values():
    arr = [-1, -5, 0, 7, 3]
    assert list(kheapsort(arr, 1)) == [-5, -1, 0, 3, 7]


def test_large_integers():
    arr = [10**30, -(10**30), 10**31]
    assert list(kheapsort(arr, 1)) == [-(10**30), 10**30, 10**31]


@pytest.mark.parametrize(
    "arr, k",
    [
        ([3, 2, 1, 5, 4], 2),
        ([5, 4, 3, 2, 1], 4),
        ([2, 1, 3], 10),
        ([1, 2, 3], 0),
    ],
)
def test_input_is_not_mutated(arr, k):
    original = list(arr)
    list(kheapsort(arr, k))
    assert arr == original


def test_returns_generator():
    assert inspect.isgenerator(kheapsort([2, 1], 1))


def test_values_are_yielded_one_at_a_time():
    gen = kheapsort([2, 1, 3], 1)
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    with pytest.raises(StopIteration):
        next(gen)


@pytest.mark.parametrize("k", [0, 1, 2, 3, 7, 20])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_seeded_almost_sorted_arrays(k, seed):
    n = 101
    arr = _block_shuffled(n, k, seed)
    assert list(kheapsort(arr, k)) == [3 * i - n for i in range(n)]


def test_long_input_small_k():
    n = 20000
    arr = _block_shuffled(n, 4, 123)
    assert list(kheapsort(arr, 4)) == [3 * i - n for i in range(n)]


def test_non_sliceable_input_raises_type_error_on_consumption():
    with pytest.raises(TypeError):
        list(kheapsort(None, 1))


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([1, "a", 2], 2))
