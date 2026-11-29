import inspect
import random

import pytest

from kheapsort import kheapsort


def _is_k_almost_sorted(arr, k):
    """Return True if every element is at most k places from its sorted position."""
    sorted_arr = sorted(arr)
    target = {v: i for i, v in enumerate(sorted_arr)}
    return all(abs(i - target[v]) <= k for i, v in enumerate(arr))


def _almost_sorted(n, k, seed, offset=0, scale=1):
    """Build a deterministic k-almost-sorted list of n unique ints.

    The sorted values are shuffled within consecutive blocks of size k+1,
    so every element stays within k places of its sorted position.
    """
    rng = random.Random(seed)
    base = [offset + i * scale for i in range(n)]
    result = []
    for start in range(0, n, k + 1):
        block = base[start:start + k + 1]
        rng.shuffle(block)
        result.extend(block)
    assert _is_k_almost_sorted(result, k)
    return result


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
# Trivial and boundary inputs
# ---------------------------------------------------------------------------

def test_empty_list_k_zero_yields_nothing():
    assert list(kheapsort([], 0)) == []


def test_empty_list_positive_k_yields_nothing():
    assert list(kheapsort([], 3)) == []


@pytest.mark.parametrize("k", [0, 1, 2, 100])
def test_single_element(k):
    assert list(kheapsort([42], k)) == [42]


def test_single_negative_element():
    assert list(kheapsort([-7], 0)) == [-7]


def test_two_elements_swapped_k_one():
    assert list(kheapsort([2, 1], 1)) == [1, 2]


def test_two_elements_sorted_k_one():
    assert list(kheapsort([1, 2], 1)) == [1, 2]


def test_k_zero_sorted_input_is_identity():
    arr = [10, 20, 30, 40, 50, 60]
    assert list(kheapsort(arr, 0)) == [10, 20, 30, 40, 50, 60]


def test_k_equal_to_length_sorts_fully():
    arr = [9, 4, 7, 1, 8]
    assert list(kheapsort(arr, len(arr))) == [1, 4, 7, 8, 9]


def test_k_greater_than_length_sorts_fully():
    arr = [9, 4, 7, 1, 8]
    assert list(kheapsort(arr, 50)) == [1, 4, 7, 8, 9]


def test_k_one_less_than_length_reverse_input():
    arr = [5, 4, 3, 2, 1]
    assert list(kheapsort(arr, len(arr) - 1)) == [1, 2, 3, 4, 5]


def test_k_equal_length_minus_one_with_min_at_end():
    arr = [6, 5, 4, 3, 2, 1]
    assert list(kheapsort(arr, 5)) == [1, 2, 3, 4, 5, 6]


# ---------------------------------------------------------------------------
# Exact displacement boundary: element must move exactly k places
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [1, 2, 3, 4, 5])
def test_maximum_displacement_at_front(k):
    # Smallest element sits k places after its sorted position at the front.
    arr = list(range(2, k + 2)) + [1] + []
    # arr = [2, 3, ..., k+1, 1]; the 1 must move from index k to index 0,
    # which is a displacement of k.
    assert len(arr) == k + 1
    assert list(kheapsort(arr, k)) == sorted(arr)


@pytest.mark.parametrize("k", [1, 2, 3, 4, 5])
def test_maximum_displacement_at_end(k):
    # Largest element sits k places before its sorted position at the end.
    arr = [k + 1] + list(range(1, k + 1))
    assert _is_k_almost_sorted(arr, k)
    assert list(kheapsort(arr, k)) == list(range(1, k + 2))


def test_displacement_exactly_k_small_case():
    arr = [4, 1, 2, 3, 0]
    # Element 0 at index 4 must move to index 0: displacement 4.
    assert list(kheapsort(arr, 4)) == [0, 1, 2, 3, 4]


def test_displacement_exactly_k_with_k_three():
    arr = [3, 0, 1, 2, 4, 5]
    assert list(kheapsort(arr, 3)) == [0, 1, 2, 3, 4, 5]


# ---------------------------------------------------------------------------
# Generated k-almost-sorted inputs (fixed seeds)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [0, 1, 2, 3, 5, 10])
@pytest.mark.parametrize("n", [1, 2, 5, 20, 100])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_generated_k_almost_sorted_matches_sorted(n, k, seed):
    arr = _almost_sorted(n, k, seed)
    assert list(kheapsort(arr, k)) == sorted(arr)


@pytest.mark.parametrize("k", [1, 3, 7])
@pytest.mark.parametrize("seed", [11, 12])
def test_generated_inputs_with_negative_values(k, seed):
    arr = _almost_sorted(30, k, seed, offset=-500, scale=3)
    assert list(kheapsort(arr, k)) == sorted(arr)


@pytest.mark.parametrize("k", [2, 4])
def test_generated_inputs_with_large_values(k):
    arr = _almost_sorted(25, k, seed=7, offset=10**12, scale=10**6)
    assert list(kheapsort(arr, k)) == sorted(arr)


def test_generated_input_with_k_larger_than_needed():
    # Declared k is larger than the true displacement; output must still be sorted.
    arr = _almost_sorted(40, 2, seed=5)
    assert list(kheapsort(arr, 10)) == sorted(arr)


# ---------------------------------------------------------------------------
# Output properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [0, 1, 4])
def test_output_is_permutation_of_input(k):
    arr = _almost_sorted(50, k, seed=3)
    out = list(kheapsort(arr, k))
    assert len(out) == len(arr)
    assert sorted(out) == sorted(arr)


def test_returns_generator_object():
    gen = kheapsort([3, 2, 1], 2)
    assert inspect.isgenerator(gen)


def test_generator_is_lazy_and_does_not_validate_on_creation():
    # Calling the generator function must not run the body yet.
    gen = kheapsort(None, 0)
    assert inspect.isgenerator(gen)


def test_first_item_is_minimum_of_first_k_plus_one():
    arr = [9, 8, 7, 1, 2, 3]
    gen = kheapsort(arr, 2)
    assert next(gen) == 7


def test_first_item_k_zero_is_first_element():
    arr = [2, 5, 9]
    gen = kheapsort(arr, 0)
    assert next(gen) == 2


def test_generator_yields_one_at_a_time_in_order():
    gen = kheapsort([3, 2, 1, 5, 4], 2)
    assert [next(gen) for _ in range(5)] == [1, 2, 3, 4, 5]
    with pytest.raises(StopIteration):
        next(gen)


def test_exhausted_generator_stays_exhausted():
    gen = kheapsort([2, 1], 1)
    assert list(gen) == [1, 2]
    assert list(gen) == []


def test_input_list_is_not_mutated():
    arr = [3, 2, 1, 5, 4]
    snapshot = list(arr)
    list(kheapsort(arr, 2))
    assert arr == snapshot


def test_input_list_not_mutated_with_large_k():
    arr = [5, 4, 3, 2, 1]
    snapshot = list(arr)
    list(kheapsort(arr, 10))
    assert arr == snapshot


def test_independent_generators_on_same_list():
    arr = [4, 3, 2, 1, 0]
    g1 = kheapsort(arr, 4)
    g2 = kheapsort(arr, 4)
    assert next(g1) == 0
    assert list(g2) == [0, 1, 2, 3, 4]
    assert list(g1) == [1, 2, 3, 4]


def test_repeated_calls_give_same_result():
    arr = _almost_sorted(30, 4, seed=9)
    assert list(kheapsort(arr, 4)) == list(kheapsort(arr, 4))


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_type_error_on_iteration():
    with pytest.raises(TypeError):
        list(kheapsort(None, 0))


def test_float_k_raises_type_error_on_iteration():
    with pytest.raises(TypeError):
        list(kheapsort([1, 2, 3], 1.5))


def test_string_k_raises_type_error_on_iteration():
    with pytest.raises(TypeError):
        list(kheapsort([1, 2, 3], "2"))
