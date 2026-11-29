import inspect
import itertools
import random

import pytest

from kheapsort import kheapsort


def max_displacement(arr):
    positions = {value: index for index, value in enumerate(sorted(arr))}
    return max((abs(i - positions[v]) for i, v in enumerate(arr)), default=0)


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
    ],
)
def test_spec_examples(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize("k", [0, 1, 5])
def test_empty_array(k):
    assert list(kheapsort([], k)) == []


@pytest.mark.parametrize("k", [0, 1, 2, 10])
def test_single_element(k):
    assert list(kheapsort([7], k)) == [7]


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([2, 1], 1, [1, 2]),
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        ([3, 1, 2], 2, [1, 2, 3]),
        ([2, 3, 1], 2, [1, 2, 3]),
        ([4, 5, 6, 1, 2, 3], 3, [1, 2, 3, 4, 5, 6]),
        ([2, 3, 4, 5, 1], 4, [1, 2, 3, 4, 5]),
        ([5, 1, 2, 3, 4], 4, [1, 2, 3, 4, 5]),
    ],
)
def test_tight_k(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize("k", [2, 3, 4, 5, 6, 100])
def test_k_larger_than_needed(k):
    assert list(kheapsort([3, 2, 1, 5, 4], k)) == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("k", [0, 1, 4, 5, 6])
def test_sorted_input_with_any_k(k):
    assert list(kheapsort([10, 20, 30, 40, 50], k)) == [10, 20, 30, 40, 50]


def test_negative_and_non_contiguous_values():
    arr = [-5, -100, 0, 42, 7, 1000]
    assert list(kheapsort(arr, 1)) == [-100, -5, 0, 7, 42, 1000]


def test_very_large_integers():
    big = 10**30
    arr = [big, -big, big + 1]
    assert list(kheapsort(arr, 1)) == [-big, big, big + 1]


@pytest.mark.parametrize("n", range(1, 8))
def test_all_permutations_with_minimal_k(n):
    expected = list(range(n))
    for perm in itertools.permutations(expected):
        arr = list(perm)
        k = max_displacement(arr)
        assert list(kheapsort(arr, k)) == expected, (arr, k)


@pytest.mark.parametrize("k", [1, 2, 7, 31])
def test_seeded_block_shuffled_arrays(k):
    rng = random.Random(1234 + k)
    expected = list(range(-500, 500, 2))
    arr = []
    for start in range(0, len(expected), k + 1):
        block = expected[start:start + k + 1]
        rng.shuffle(block)
        arr.extend(block)
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize("k", [0, 2, 4, 10])
def test_input_is_not_mutated(k):
    arr = [1, 2, 3, 4, 5] if k == 0 else [3, 2, 1, 5, 4]
    original = list(arr)
    list(kheapsort(arr, k))
    assert arr == original


def test_returns_generator():
    assert inspect.isgenerator(kheapsort([2, 1], 1))


def test_yields_incrementally_and_then_stops():
    gen = kheapsort([2, 1, 3], 1)
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    with pytest.raises(StopIteration):
        next(gen)


def test_comparison_count_scales_with_k_not_n():
    class CountingInt(int):
        comparisons = 0

        def __lt__(self, other):
            CountingInt.comparisons += 1
            return int(self) < int(other)

    n = 4096
    values = []
    for i in range(0, n, 2):
        values.extend([i + 1, i])
    arr = [CountingInt(v) for v in values]

    result = list(kheapsort(arr, 1))
    used = CountingInt.comparisons

    assert [int(v) for v in result] == list(range(n))
    assert used <= 4 * n


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort(None, 1))


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([1, "a", 2], 1))


def test_non_integer_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([2, 1, 3], 1.5))
