import inspect
import random
import types

import pytest

from kheapsort import kheapsort


def _make_k_almost_sorted(n, k, seed):
    """Return (almost_sorted, sorted_vals) where each element is at most k
    places from its sorted position. Built by shuffling disjoint blocks of
    size k+1 in a sorted list, so displacement never exceeds k."""
    rng = random.Random(seed)
    sorted_vals = sorted(rng.sample(range(-10_000, 10_000), n))
    out = []
    for start in range(0, n, k + 1):
        block = sorted_vals[start:start + k + 1]
        rng.shuffle(block)
        out.extend(block)
    return out, sorted_vals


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
# Empty and single-element inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [0, 1, 2, 10])
def test_empty_input_yields_nothing(k):
    assert list(kheapsort([], k)) == []


@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([7], 0, [7]),
        ([7], 1, [7]),
        ([7], 5, [7]),
        ([-3], 0, [-3]),
    ],
)
def test_single_element(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


# ---------------------------------------------------------------------------
# k = 0 : input is already sorted, output must equal input
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [1, 2],
        [1, 2, 3, 4, 5],
        [-5, -1, 0, 3, 9],
        list(range(100)),
    ],
)
def test_k_zero_on_sorted_input_is_identity(arr):
    assert list(kheapsort(arr, 0)) == arr


# ---------------------------------------------------------------------------
# k >= len(arr): heap holds everything, so output is fully sorted
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 1, 2], 3, [1, 2, 3]),
        ([3, 1, 2], 4, [1, 2, 3]),
        ([3, 1, 2], 10, [1, 2, 3]),
        ([9, -4, 0, 7], 100, [-4, 0, 7, 9]),
    ],
)
def test_k_at_least_length_sorts_fully(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


# ---------------------------------------------------------------------------
# Small hand-picked displacement boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        # adjacent swaps, displacement 1
        ([2, 1, 4, 3, 6, 5], 1, [1, 2, 3, 4, 5, 6]),
        # element 1 at index 2 needs displacement exactly 2
        ([2, 3, 1], 2, [1, 2, 3]),
        # element 1 at index 3 needs displacement exactly 3
        ([3, 4, 5, 1, 2], 3, [1, 2, 3, 4, 5]),
        # element 5 at index 0 needs displacement exactly 4 (= n-1)
        ([5, 1, 2, 3, 4], 4, [1, 2, 3, 4, 5]),
        # element 1 at last index needs displacement exactly n-1
        ([2, 3, 4, 5, 1], 4, [1, 2, 3, 4, 5]),
        # two elements each displaced by k
        ([4, 5, 1, 2, 3], 3, [1, 2, 3, 4, 5]),
        # negative and large magnitudes
        ([-1, -3, -2, 10**12, 10**12 - 1], 2, [-3, -2, -1, 10**12 - 1, 10**12]),
    ],
)
def test_displacement_boundaries(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


# ---------------------------------------------------------------------------
# Generated almost-sorted inputs with exact displacement k
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", range(0, 8))
def test_generated_inputs_for_each_small_k(k):
    arr, expected = _make_k_almost_sorted(n=40, k=k, seed=100 + k)
    assert list(kheapsort(arr, k)) == expected


@pytest.mark.parametrize(
    "n, k",
    [
        (1, 0),
        (2, 1),
        (10, 0),
        (10, 1),
        (10, 3),
        (10, 9),
        (50, 7),
        (200, 1),
        (200, 199),
        (1000, 30),
    ],
)
def test_generated_inputs_across_sizes(n, k):
    arr, expected = _make_k_almost_sorted(n=n, k=k, seed=n * 31 + k)
    assert list(kheapsort(arr, k)) == expected


def test_generator_helper_respects_precondition():
    # Sanity check on the test helper itself: every element is at most k
    # places from its sorted position.
    k = 5
    arr, sorted_vals = _make_k_almost_sorted(n=60, k=k, seed=42)
    pos = {v: i for i, v in enumerate(sorted_vals)}
    for i, v in enumerate(arr):
        assert abs(i - pos[v]) <= k


# ---------------------------------------------------------------------------
# Output properties
# ---------------------------------------------------------------------------

def test_output_length_matches_input_length():
    arr, _ = _make_k_almost_sorted(n=75, k=6, seed=9)
    assert len(list(kheapsort(arr, 6))) == 75


def test_output_is_permutation_of_input():
    arr, _ = _make_k_almost_sorted(n=75, k=6, seed=11)
    assert sorted(kheapsort(arr, 6)) == sorted(arr)


def test_output_is_strictly_increasing():
    arr, _ = _make_k_almost_sorted(n=300, k=12, seed=13)
    out = list(kheapsort(arr, 12))
    assert all(a < b for a, b in zip(out, out[1:]))


def test_returns_generator():
    result = kheapsort([1, 2, 3], 0)
    assert inspect.isgenerator(result)
    assert isinstance(result, types.GeneratorType)


def test_generator_is_its_own_iterator():
    gen = kheapsort([2, 1], 1)
    assert iter(gen) is gen


def test_yields_incrementally():
    gen = kheapsort([3, 2, 1, 5, 4], 2)
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    assert next(gen) == 4
    assert next(gen) == 5
    with pytest.raises(StopIteration):
        next(gen)


def test_exhausted_generator_stays_exhausted():
    gen = kheapsort([1], 0)
    assert list(gen) == [1]
    assert list(gen) == []


def test_input_list_is_not_mutated():
    arr = [3, 2, 1, 5, 4]
    snapshot = list(arr)
    list(kheapsort(arr, 2))
    assert arr == snapshot


def test_input_list_not_mutated_for_k_zero_and_large_k():
    arr = [1, 2, 3]
    snapshot = list(arr)
    list(kheapsort(arr, 0))
    list(kheapsort(arr, 50))
    assert arr == snapshot


def test_two_generators_are_independent():
    arr = [2, 1, 4, 3]
    g1 = kheapsort(arr, 1)
    g2 = kheapsort(arr, 1)
    assert next(g1) == 1
    assert list(g2) == [1, 2, 3, 4]
    assert list(g1) == [2, 3, 4]


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_type_error_on_iteration():
    with pytest.raises(TypeError):
        list(kheapsort(None, 0))


def test_non_sequence_input_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort(5, 0))


@pytest.mark.parametrize("bad_k", ["2", 2.0, None])
def test_non_int_k_raises_type_error(bad_k):
    with pytest.raises(TypeError):
        list(kheapsort([3, 1, 2], bad_k))


# ---------------------------------------------------------------------------
# Larger input (still fast)
# ---------------------------------------------------------------------------

def test_large_input_with_moderate_k():
    arr, expected = _make_k_almost_sorted(n=20_000, k=100, seed=2024)
    assert list(kheapsort(arr, 100)) == expected
