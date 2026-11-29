import inspect
import itertools
import random

import pytest

from kheapsort import kheapsort


def max_displacement(arr):
    target = {value: index for index, value in enumerate(sorted(arr))}
    return max((abs(i - target[v]) for i, v in enumerate(arr)), default=0)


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


@pytest.mark.parametrize("k", [0, 1, 2, 10])
def test_single_element(k):
    assert list(kheapsort([42], k)) == [42]


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([2, 1], 1, [1, 2]),
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        ([3, 1, 2], 2, [1, 2, 3]),
        ([2, 3, 1], 2, [1, 2, 3]),
        ([5, 1, 2, 3, 4], 4, [1, 2, 3, 4, 5]),
        ([2, 3, 4, 5, 1], 4, [1, 2, 3, 4, 5]),
        ([4, 5, 6, 1, 2, 3], 3, [1, 2, 3, 4, 5, 6]),
        ([1, 2, 3, 6, 5, 4], 2, [1, 2, 3, 4, 5, 6]),
    ],
)
def test_displacement_exactly_k(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize("k", [1, 2, 5, 100])
def test_sorted_input_with_larger_k(k):
    assert list(kheapsort([1, 2, 3, 4, 5], k)) == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("k", [4, 5, 6, 1000])
def test_k_around_and_above_length(k):
    assert list(kheapsort([5, 3, 1, 4, 2], k)) == [1, 2, 3, 4, 5]


def test_negative_and_zero_values():
    arr = [0, -5, -1, 7, 3]
    assert list(kheapsort(arr, 2)) == [-5, -1, 0, 3, 7]


def test_large_magnitude_values():
    arr = [10**30, -(10**30), 0]
    assert list(kheapsort(arr, 1 + 1)) == [-(10**30), 0, 10**30]


def test_non_contiguous_values():
    arr = [20, 10, 400, 35, 1000]
    assert list(kheapsort(arr, 1)) == [10, 20, 35, 400, 1000]


@pytest.mark.parametrize("n", range(0, 7))
def test_all_small_permutations_with_every_valid_k(n):
    expected = list(range(n))
    for perm in itertools.permutations(expected):
        arr = list(perm)
        for k in range(max_displacement(arr), n + 2):
            assert list(kheapsort(arr, k)) == expected, (arr, k)


@pytest.mark.parametrize("k", [1, 3, 7, 20])
def test_block_shuffled_larger_input(k):
    rng = random.Random(1234 + k)
    expected = list(range(500))
    arr = []
    for start in range(0, len(expected), k + 1):
        block = expected[start:start + k + 1]
        rng.shuffle(block)
        arr.extend(block)
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize(
    "arr, k",
    [
        ([3, 2, 1, 5, 4], 2),
        ([5, 4, 3, 2, 1], 4),
        ([1, 2, 3], 0),
        ([2, 1], 10),
    ],
)
def test_input_is_not_mutated(arr, k):
    original = list(arr)
    list(kheapsort(arr, k))
    assert arr == original


def test_returns_generator():
    assert inspect.isgenerator(kheapsort([2, 1], 1))


def test_yields_one_element_at_a_time_then_stops():
    gen = kheapsort([2, 1, 3], 1)
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    with pytest.raises(StopIteration):
        next(gen)


def test_repeated_calls_are_independent():
    first = kheapsort([2, 1, 4, 3], 1)
    second = kheapsort([30, 10, 20], 2)
    assert next(first) == 1
    assert next(second) == 10
    assert list(first) == [2, 3, 4]
    assert list(second) == [20, 30]


def test_comparison_count_scales_with_k_not_n():
    class CountingInt(int):
        comparisons = 0

        def __lt__(self, other):
            CountingInt.comparisons += 1
            return int.__lt__(self, other)

    n = 4096
    arr = [CountingInt(i ^ 1) for i in range(n)]
    result = list(kheapsort(arr, 1))
    assert result == list(range(n))
    assert CountingInt.comparisons <= 5 * n


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort(None, 1))


@pytest.mark.parametrize("bad_k", [1.5, "2"])
def test_non_integer_k_raises_type_error(bad_k):
    with pytest.raises(TypeError):
        list(kheapsort([2, 1, 3], bad_k))


def test_incomparable_elements_raise_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([1, "a", 2], 2))
