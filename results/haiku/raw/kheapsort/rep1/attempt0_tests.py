import random
import types

import pytest

from kheapsort import kheapsort


def reversed_blocks(n, k):
    """Reverse consecutive blocks of size k+1 over range(n).

    Each element stays inside its block, so its displacement is at most k,
    and the first element of each block is displaced by exactly k when the
    block is full.
    """
    values = list(range(n))
    out = []
    for start in range(0, n, k + 1):
        block = values[start:start + k + 1]
        out.extend(reversed(block))
    return out


def shuffled_blocks(n, k, seed):
    """Shuffle consecutive blocks of size k+1 over range(n) with a fixed seed."""
    rng = random.Random(seed)
    values = list(range(n))
    out = []
    for start in range(0, n, k + 1):
        block = values[start:start + k + 1]
        rng.shuffle(block)
        out.extend(block)
    return out


def assert_valid_input(arr, k):
    """Check the preconditions of the spec: unique elements and displacement <= k."""
    assert len(set(arr)) == len(arr)
    sorted_pos = {v: i for i, v in enumerate(sorted(arr))}
    for i, v in enumerate(arr):
        assert abs(i - sorted_pos[v]) <= k, (i, v, k)


# ---------------------------------------------------------------------------
# Examples from the specification
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Return type and laziness
# ---------------------------------------------------------------------------

def test_returns_generator():
    assert isinstance(kheapsort([2, 1], 1), types.GeneratorType)


def test_first_yielded_value_is_minimum():
    gen = kheapsort([3, 2, 1, 5, 4], 2)
    assert next(gen) == 1


def test_yields_incrementally_in_order():
    gen = kheapsort([3, 2, 1, 5, 4], 2)
    assert [next(gen) for _ in range(5)] == [1, 2, 3, 4, 5]
    with pytest.raises(StopIteration):
        next(gen)


def test_does_not_mutate_input():
    arr = [3, 2, 1, 5, 4]
    snapshot = list(arr)
    list(kheapsort(arr, 2))
    assert arr == snapshot


def test_output_is_new_list_contents_not_input_object():
    arr = [2, 1, 4, 3]
    result = list(kheapsort(arr, 1))
    assert result == [1, 2, 3, 4]
    assert arr == [2, 1, 4, 3]


# ---------------------------------------------------------------------------
# Edge cases: empty and single-element inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [0, 1, 3, 100])
def test_empty_input_yields_nothing(k):
    assert list(kheapsort([], k)) == []


@pytest.mark.parametrize("k", [0, 1, 3])
def test_single_element_input(k):
    assert list(kheapsort([7], k)) == [7]


def test_single_negative_element():
    assert list(kheapsort([-42], 0)) == [-42]


# ---------------------------------------------------------------------------
# k = 0 boundary: input must already be sorted
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [1, 2],
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        [-5, -3, 0, 4, 9],
        [10**18, 10**18 + 1, 10**18 + 2],
    ],
)
def test_k_zero_on_sorted_input_is_identity(arr):
    assert list(kheapsort(arr, 0)) == arr


# ---------------------------------------------------------------------------
# k >= len(arr): whole input fits in heap
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [4, 5, 6, 100])
def test_k_at_least_length_sorts_everything(k):
    arr = [4, 1, 3, 2]
    assert list(kheapsort(arr, k)) == [1, 2, 3, 4]


def test_k_equal_length_on_reversed_input():
    arr = [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
    assert list(kheapsort(arr, len(arr))) == list(range(10))


# ---------------------------------------------------------------------------
# Sorted input with any k
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", range(0, 10))
def test_sorted_input_any_k(k):
    arr = list(range(10))
    assert list(kheapsort(arr, k)) == arr


# ---------------------------------------------------------------------------
# Maximum displacement exactly k (catches heap sized k-1 or wrong drain)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", range(1, 9))
def test_fully_reversed_with_k_equal_n_minus_1(n):
    arr = list(range(n))[::-1]
    assert_valid_input(arr, n - 1)
    assert list(kheapsort(arr, n - 1)) == list(range(n))


@pytest.mark.parametrize("k", range(1, 7))
def test_reversed_blocks_displacement_exactly_k(k):
    n = 4 * (k + 1)
    arr = reversed_blocks(n, k)
    assert_valid_input(arr, k)
    assert list(kheapsort(arr, k)) == list(range(n))


@pytest.mark.parametrize("k", range(1, 6))
def test_reversed_blocks_with_partial_last_block(k):
    n = 3 * (k + 1) + max(1, k // 2)
    arr = reversed_blocks(n, k)
    assert_valid_input(arr, k)
    assert list(kheapsort(arr, k)) == list(range(n))


def test_first_element_displaced_by_exactly_k():
    arr = [4, 3, 2, 1, 0]
    assert list(kheapsort(arr, 4)) == [0, 1, 2, 3, 4]


def test_one_step_swap_with_k_one():
    arr = [1, 0, 3, 2, 5, 4]
    assert list(kheapsort(arr, 1)) == [0, 1, 2, 3, 4, 5]


# ---------------------------------------------------------------------------
# Random (fixed-seed) almost-sorted inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "n, k, seed",
    [
        (1, 1, 0),
        (2, 1, 1),
        (5, 2, 2),
        (10, 3, 3),
        (17, 4, 4),
        (25, 5, 5),
        (50, 7, 6),
        (100, 10, 7),
        (100, 1, 8),
        (100, 99, 9),
    ],
)
def test_fixed_seed_block_shuffles(n, k, seed):
    arr = shuffled_blocks(n, k, seed)
    assert_valid_input(arr, k)
    assert list(kheapsort(arr, k)) == list(range(n))


def test_larger_input_performance_and_correctness():
    n, k = 5000, 30
    arr = shuffled_blocks(n, k, 12345)
    assert_valid_input(arr, k)
    assert list(kheapsort(arr, k)) == list(range(n))


# ---------------------------------------------------------------------------
# Value types: negatives, zero, large magnitudes
# ---------------------------------------------------------------------------

def test_negative_and_mixed_sign_values():
    arr = [-1, -3, -2, 0, 2, 1]
    assert_valid_input(arr, 2)
    assert list(kheapsort(arr, 2)) == [-3, -2, -1, 0, 1, 2]


def test_large_magnitude_values():
    base = 10**18
    arr = [base + 2, base, base + 1]
    assert_valid_input(arr, 2)
    assert list(kheapsort(arr, 2)) == [base, base + 1, base + 2]


def test_output_contains_all_input_elements():
    arr = shuffled_blocks(30, 4, 99)
    result = list(kheapsort(arr, 4))
    assert len(result) == len(arr)
    assert sorted(result) == sorted(arr)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_float_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([2, 1], 1.5))


def test_string_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([2, 1], "2"))
