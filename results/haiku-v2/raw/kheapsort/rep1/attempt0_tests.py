import random
import types

import pytest

from kheapsort import kheapsort


def _run(arr, k):
    return list(kheapsort(arr, k))


def _block_k_sorted(n, k, seed, reverse=False):
    """Build a permutation of range(n) where each element is at most k places
    from its sorted position, by permuting disjoint blocks of size k+1."""
    rng = random.Random(seed)
    vals = list(range(n))
    out = []
    for start in range(0, n, k + 1):
        block = vals[start:start + k + 1]
        if reverse:
            block.reverse()
        else:
            rng.shuffle(block)
        out.extend(block)
    return out


# --- Examples from the specification ---

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
    ],
)
def test_spec_examples(arr, k, expected):
    assert _run(arr, k) == expected


# --- Edge cases: empty and single-element inputs ---

@pytest.mark.parametrize("k", [0, 1, 5])
def test_empty_input_yields_nothing(k):
    assert _run([], k) == []


@pytest.mark.parametrize("k", [0, 1, 10])
def test_single_element(k):
    assert _run([7], k) == [7]


# --- Small k-sorted inputs with exact expected output ---

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([2, 1], 1, [1, 2]),
        ([1, 2], 1, [1, 2]),
        ([1, 2], 5, [1, 2]),
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        ([4, 2, 3, 1], 3, [1, 2, 3, 4]),
        ([9, 3, 7, 1], 3, [1, 3, 7, 9]),
    ],
)
def test_small_k_sorted_inputs(arr, k, expected):
    assert _run(arr, k) == expected


# --- k at or beyond the length of arr (heap holds the whole input) ---

@pytest.mark.parametrize("k", [4, 5, 100])
def test_k_at_least_length_sorts_fully(k):
    assert _run([9, 3, 7, 1], k) == [1, 3, 7, 9]


def test_k_equal_length_minus_one_reversed():
    assert _run([5, 4, 3, 2, 1], 4) == [1, 2, 3, 4, 5]


# --- Boundary displacement: element moved exactly k places ---

def test_element_displaced_right_by_exactly_k():
    # 0 belongs at index 0 but sits at index 3 with k=3
    assert _run([1, 2, 3, 0], 3) == [0, 1, 2, 3]


def test_element_displaced_left_by_exactly_k():
    # 3 belongs at index 3 but sits at index 0 with k=3
    assert _run([3, 0, 1, 2], 3) == [0, 1, 2, 3]


def test_first_output_is_global_minimum_when_k_sorted():
    assert next(kheapsort([3, 2, 1, 5, 4], 2)) == 1


def test_partial_consumption_yields_smallest_prefix():
    gen = kheapsort([3, 2, 1, 5, 4], 2)
    assert [next(gen), next(gen), next(gen)] == [1, 2, 3]


# --- Negative and large values ---

def test_negative_values():
    assert _run([-3, -1, -2, 0], 2) == [-3, -2, -1, 0]


def test_large_magnitude_values():
    big = 10 ** 12
    assert _run([big, -big, 0], 2) == [-big, 0, big]


# --- Already sorted input with varied k ---

@pytest.mark.parametrize("k", [0, 1, 5, 49, 50, 60])
def test_already_sorted_for_various_k(k):
    assert _run(list(range(50)), k) == list(range(50))


# --- Reverse-sorted input where k = n - 1 is the exact precondition bound ---

@pytest.mark.parametrize("n", [1, 2, 5, 10])
def test_reversed_with_k_equal_n_minus_one(n):
    arr = list(range(n))[::-1]
    assert _run(arr, n - 1) == list(range(n))


# --- Stress tests with fixed seeds and exact expected output ---

@pytest.mark.parametrize(
    "n, k",
    [(1, 0), (2, 1), (3, 1), (10, 2), (10, 9), (100, 0), (100, 7), (500, 5), (500, 20)],
)
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_block_shuffled_input_sorts_exactly(n, k, seed):
    arr = _block_k_sorted(n, k, seed)
    assert _run(arr, k) == list(range(n))


@pytest.mark.parametrize(
    "n, k",
    [(1, 0), (2, 1), (10, 2), (10, 9), (100, 7), (500, 20)],
)
def test_block_reversed_input_sorts_exactly(n, k):
    arr = _block_k_sorted(n, k, 0, reverse=True)
    assert _run(arr, k) == list(range(n))


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_output_is_permutation_of_input(seed):
    arr = _block_k_sorted(200, 4, seed)
    out = _run(arr, 4)
    assert len(out) == len(arr)
    assert sorted(out) == sorted(arr)
    assert out == sorted(arr)


# --- Behavioral properties ---

def test_returns_generator_object():
    gen = kheapsort([1, 2, 3], 1)
    assert isinstance(gen, types.GeneratorType)


def test_generator_is_its_own_iterator():
    gen = kheapsort([1, 2, 3], 1)
    assert iter(gen) is gen


def test_generator_is_exhausted_after_full_iteration():
    gen = kheapsort([2, 1, 3], 1)
    assert list(gen) == [1, 2, 3]
    assert list(gen) == []


def test_input_list_is_not_mutated():
    arr = [3, 2, 1, 5, 4]
    original = list(arr)
    _run(arr, 2)
    assert arr == original


def test_independent_generators_give_same_result():
    arr = [3, 2, 1, 5, 4]
    assert _run(arr, 2) == _run(arr, 2)


# --- Error conditions ---

def test_none_arr_raises_on_iteration():
    gen = kheapsort(None, 0)  # generator creation itself does not run the body
    with pytest.raises(TypeError):
        list(gen)


def test_string_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([1, 2, 3], "1"))


def test_float_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([1, 2, 3], 1.0))
