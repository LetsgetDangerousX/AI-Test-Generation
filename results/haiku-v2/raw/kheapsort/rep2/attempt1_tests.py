import random
import types

import pytest

from kheapsort import kheapsort


def max_displacement(arr):
    """Return the largest distance any element is from its sorted position."""
    if not arr:
        return 0
    sorted_arr = sorted(arr)
    target = {v: i for i, v in enumerate(sorted_arr)}
    return max(abs(i - target[v]) for i, v in enumerate(arr))


def block_reversed(n, k):
    """Build an array of values 0..n-1 by reversing consecutive blocks of size k+1.

    Each element moves at most k positions, so the precondition holds and the
    first element of each block is displaced by exactly k (when a full block exists).
    """
    base = list(range(n))
    out = []
    for start in range(0, n, k + 1):
        out.extend(reversed(base[start:start + k + 1]))
    return out


def block_shuffled(n, k, seed):
    """Shuffle values 0..n-1 independently within aligned blocks of size k+1.

    Elements never leave their block, so each is displaced by at most k.
    """
    rng = random.Random(seed)
    base = list(range(n))
    out = []
    for start in range(0, n, k + 1):
        block = base[start:start + k + 1]
        rng.shuffle(block)
        out.extend(block)
    return out


# ---------------------------------------------------------------------------
# Spec examples and small normal cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        ([-2, -3, -1, 0], 1, [-3, -2, -1, 0]),
        ([10, 0, 1000000, -5], 3, [-5, 0, 10, 1000000]),
        ([2, 1], 1, [1, 2]),
    ],
)
def test_normal_cases(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


# ---------------------------------------------------------------------------
# Edge cases: empty and single-element inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [0, 1, 5, 100])
def test_empty_array_yields_nothing(k):
    assert list(kheapsort([], k)) == []


@pytest.mark.parametrize("k", [0, 1, 2, 10])
def test_single_element_array(k):
    assert list(kheapsort([42], k)) == [42]


@pytest.mark.parametrize("value", [0, -1, 7, -10**9, 10**9])
def test_single_element_values_preserved(value):
    assert list(kheapsort([value], 0)) == [value]


# ---------------------------------------------------------------------------
# k = 0 behaviour
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50])
def test_k_zero_on_sorted_input_is_identity(n):
    arr = list(range(-n // 2, -n // 2 + n))
    assert list(kheapsort(arr, 0)) == arr


def test_k_zero_on_sorted_input_keeps_exact_order():
    arr = [1, 2, 3, 4, 5]
    assert list(kheapsort(arr, 0)) == [1, 2, 3, 4, 5]


# ---------------------------------------------------------------------------
# Boundary values of k
# ---------------------------------------------------------------------------

def test_k_equals_len_minus_one_reversed():
    arr = [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
    assert list(kheapsort(arr, len(arr) - 1)) == list(range(10))


def test_k_equals_len_on_reversed_input():
    arr = [4, 3, 2, 1, 0]
    assert list(kheapsort(arr, len(arr))) == [0, 1, 2, 3, 4]


@pytest.mark.parametrize("k", [6, 10, 1000])
def test_k_larger_than_length_sorts_fully(k):
    arr = [5, 3, 0, 4, 1, 2]
    assert list(kheapsort(arr, k)) == [0, 1, 2, 3, 4, 5]


def test_k_one_swaps_adjacent_pairs():
    arr = [2, 1, 4, 3, 6, 5, 8, 7]
    assert list(kheapsort(arr, 1)) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_first_element_moves_to_index_k():
    # Element 0 sits at index k, displaced by exactly k positions.
    k = 3
    arr = [1, 2, 3, 0, 4, 5, 6, 7, 8, 9]
    assert max_displacement(arr) == k
    assert list(kheapsort(arr, k)) == list(range(10))


def test_last_element_moves_to_index_zero():
    # Element n-1 is at index 0, displaced by n-1 = k positions.
    n = 8
    arr = [n - 1] + list(range(n - 1))
    assert max_displacement(arr) == n - 1
    assert list(kheapsort(arr, n - 1)) == list(range(n))


def test_element_displaced_exactly_k_forward_and_back():
    # Values 0..6 with k=2: 0 is 2 places late, 6 is 1 place early, 5 is 1 place late.
    arr = [1, 2, 0, 3, 4, 6, 5]
    assert max_displacement(arr) == 2
    assert list(kheapsort(arr, 2)) == list(range(7))


# ---------------------------------------------------------------------------
# Exact-displacement inputs: the heap must hold k elements to succeed.
# A buggy implementation with a smaller window fails these.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", range(1, 9))
@pytest.mark.parametrize("extra", [0, 1, 4])
def test_minimum_element_k_places_late(k, extra):
    n = k + 1 + extra
    arr = list(range(1, k + 1)) + [0] + list(range(k + 1, n))
    assert len(arr) == n
    assert max_displacement(arr) == k
    assert list(kheapsort(arr, k)) == list(range(n))


@pytest.mark.parametrize("k", range(1, 9))
@pytest.mark.parametrize("extra", [0, 1, 4])
def test_maximum_element_k_places_early(k, extra):
    n = k + 1 + extra
    arr = [n - 1] + list(range(n - 1))
    # Moving the maximum to the front displaces it by n-1; restrict to k == n-1.
    if k != n - 1:
        arr = [k] + list(range(k)) + list(range(k + 1, n))
    assert max_displacement(arr) == k
    assert list(kheapsort(arr, k)) == list(range(n))


# ---------------------------------------------------------------------------
# Systematic block-reversed inputs (displacement exactly k)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 13, 20])
@pytest.mark.parametrize("k", [0, 1, 2, 3, 5, 7])
def test_block_reversed_inputs_sort_correctly(n, k):
    arr = block_reversed(n, k)
    assert sorted(arr) == list(range(n))
    assert max_displacement(arr) <= k
    assert list(kheapsort(arr, k)) == list(range(n))


@pytest.mark.parametrize("k", [1, 4, 9])
def test_block_reversed_with_shifted_values(k):
    n = 15
    arr = [v - 7 for v in block_reversed(n, k)]
    assert list(kheapsort(arr, k)) == sorted(arr)


@pytest.mark.parametrize("seed", [1, 7, 12345])
@pytest.mark.parametrize("k", [1, 2, 4, 8])
def test_block_shuffled_inputs_sort_correctly(seed, k):
    n = 25
    arr = block_shuffled(n, k, seed)
    assert sorted(arr) == list(range(n))
    assert max_displacement(arr) <= k
    assert list(kheapsort(arr, k)) == list(range(n))


def test_large_almost_sorted_input():
    n = 2000
    k = 30
    arr = block_reversed(n, k)
    assert list(kheapsort(arr, k)) == list(range(n))


# ---------------------------------------------------------------------------
# Output size and content
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [0, 1, 3, 6])
def test_output_length_matches_input(k):
    arr = block_reversed(12, min(k, 11))
    assert len(list(kheapsort(arr, k))) == len(arr)


def test_output_is_permutation_of_input():
    # Valid precondition: every element within 3 places of its sorted index.
    arr = [2, 0, 1, 5, 3, 4, 6]
    assert max_displacement(arr) <= 3
    out = list(kheapsort(arr, 3))
    assert sorted(out) == sorted(arr)
    assert out == sorted(arr)


def test_output_contains_only_ints():
    out = list(kheapsort([3, 2, 1], 2))
    assert all(type(x) is int for x in out)


# ---------------------------------------------------------------------------
# Generator behaviour
# ---------------------------------------------------------------------------

def test_returns_generator_object():
    g = kheapsort([2, 1], 1)
    assert isinstance(g, types.GeneratorType)


def test_generator_is_its_own_iterator():
    g = kheapsort([2, 1], 1)
    assert iter(g) is g


def test_first_value_is_minimum_of_first_window():
    # Minimum of the first k+1 elements [3, 2, 1] is 1.
    g = kheapsort([3, 2, 1, 5, 4], 2)
    assert next(g) == 1


def test_generator_exhausts_then_stops():
    g = kheapsort([2, 1], 1)
    assert list(g) == [1, 2]
    with pytest.raises(StopIteration):
        next(g)


def test_second_iteration_yields_nothing():
    g = kheapsort([2, 1], 1)
    list(g)
    assert list(g) == []


def test_calling_function_is_lazy_for_invalid_input():
    # Generator body has not run yet, so no error is raised on call.
    g = kheapsort(None, 1)
    with pytest.raises(TypeError):
        next(g)


# ---------------------------------------------------------------------------
# Input is not mutated
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k",
    [
        ([3, 2, 1, 5, 4], 2),
        ([5, 4, 3, 2, 1], 4),
        ([2, 1, 4, 3], 1),
        ([1, 2, 3], 0),
    ],
)
def test_input_list_not_mutated(arr, k):
    original = list(arr)
    list(kheapsort(arr, k))
    assert arr == original


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_float_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([3, 2, 1], 1.5))


def test_none_arr_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort(None, 1))
