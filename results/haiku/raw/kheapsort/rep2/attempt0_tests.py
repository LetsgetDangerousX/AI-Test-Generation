import random
import time
import types

import pytest

from kheapsort import kheapsort


def _block_reversed(n, k):
    """Sorted range(n) with each consecutive block of size k+1 reversed.

    Every element moves at most k places from its sorted position.
    """
    out = list(range(n))
    m = k + 1
    for start in range(0, n, m):
        out[start:start + m] = out[start:start + m][::-1]
    return out


def _block_rotated(n, k, seed):
    """Sorted range(n) with each block of size k+1 rotated by a seeded amount.

    A rotation of a block of size m moves each element at most m-1 = k places.
    """
    rng = random.Random(seed)
    out = list(range(n))
    m = k + 1
    for start in range(0, n, m):
        block = out[start:start + m]
        r = rng.randrange(len(block))
        out[start:start + m] = block[r:] + block[:r]
    return out


def _seeded_permutation(n, seed):
    rng = random.Random(seed)
    values = list(range(n))
    rng.shuffle(values)
    return values


def _max_displacement(arr):
    order = sorted(arr)
    pos = {v: i for i, v in enumerate(order)}
    return max((abs(i - pos[v]) for i, v in enumerate(arr)), default=0)


# ---------- Spec examples and small hand-checked cases ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 2, 1, 5, 4], 2, [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], 4, [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),
        ([2, 1], 1, [1, 2]),
        ([1, 0], 1, [0, 1]),
        ([1], 0, [1]),
        ([1], 1, [1]),
        ([1], 5, [1]),
        ([], 0, []),
        ([], 3, []),
        ([-1, 0, -3, 2], 2, [-3, -1, 0, 2]),
        ([10**18, -10**18, 0], 2, [-10**18, 0, 10**18]),
    ],
)
def test_known_inputs(arr, k, expected):
    assert list(kheapsort(arr, k)) == expected


def test_three_element_displacement_two():
    # Element 0 sits at index 2 and must come out first.
    assert list(kheapsort([2, 1, 0], 2)) == [0, 1, 2]


def test_adjacent_swaps_with_k_one():
    arr = [1, 0, 3, 2, 5, 4, 7, 6]
    assert list(kheapsort(arr, 1)) == list(range(8))


def test_first_element_is_minimum_when_displaced_maximally():
    # Smallest element at the last index of a window of size k+1.
    arr = [4, 3, 2, 1, 0]
    assert list(kheapsort(arr, 4)) == [0, 1, 2, 3, 4]


# ---------- Return type and laziness ----------

def test_returns_generator_object():
    result = kheapsort([1, 2, 3], 1)
    assert isinstance(result, types.GeneratorType)


def test_generator_not_list():
    assert not isinstance(kheapsort([1, 2, 3], 1), list)


def test_first_next_yields_minimum():
    gen = kheapsort([3, 2, 1, 5, 4], 2)
    assert next(gen) == 1


def test_generator_exhausts_after_all_elements():
    gen = kheapsort([2, 1], 1)
    assert next(gen) == 1
    assert next(gen) == 2
    with pytest.raises(StopIteration):
        next(gen)


def test_iterating_twice_on_same_generator_yields_nothing_second_time():
    gen = kheapsort([2, 1, 3], 1)
    assert list(gen) == [1, 2, 3]
    assert list(gen) == []


# ---------- k = 0 and boundary k values ----------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 100])
def test_k_zero_passes_sorted_input_through(n):
    arr = list(range(n))
    assert list(kheapsort(arr, 0)) == arr


def test_k_zero_with_empty_list():
    assert list(kheapsort([], 0)) == []


@pytest.mark.parametrize("n", [1, 2, 5, 10])
def test_k_equal_to_length(n):
    arr = _seeded_permutation(n, seed=n)
    assert list(kheapsort(arr, n)) == list(range(n))


@pytest.mark.parametrize("n", [1, 2, 5, 10])
def test_k_greater_than_length(n):
    arr = _seeded_permutation(n, seed=n + 100)
    assert list(kheapsort(arr, n + 50)) == list(range(n))


def test_k_exactly_length_minus_one_full_reverse():
    n = 12
    arr = list(range(n))[::-1]
    assert _max_displacement(arr) <= n - 1
    assert list(kheapsort(arr, n - 1)) == list(range(n))


# ---------- Maximum displacement exactly k (block reversal) ----------

@pytest.mark.parametrize(
    "n, k",
    [
        (1, 1),
        (2, 1),
        (5, 1),
        (5, 2),
        (5, 4),
        (7, 3),
        (10, 3),
        (11, 3),
        (30, 7),
        (100, 1),
        (100, 50),
        (100, 99),
    ],
)
def test_block_reversed_inputs_sort_correctly(n, k):
    arr = _block_reversed(n, k)
    assert _max_displacement(arr) <= k
    assert list(kheapsort(arr, k)) == list(range(n))


@pytest.mark.parametrize("k", range(1, 11))
def test_single_block_reversed_exactly_k(k):
    # One block of size k+1 reversed: the first element is displaced by k.
    arr = list(range(k, -1, -1))
    assert _max_displacement(arr) == k
    assert list(kheapsort(arr, k)) == list(range(k + 1))


# ---------- Seeded random k-sorted inputs (block rotation) ----------

@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize(
    "n, k",
    [(10, 2), (10, 3), (25, 4), (50, 1), (50, 7), (64, 8)],
)
def test_block_rotated_inputs_sort_correctly(seed, n, k):
    arr = _block_rotated(n, k, seed)
    assert _max_displacement(arr) <= k
    assert list(kheapsort(arr, k)) == list(range(n))


@pytest.mark.parametrize("seed", range(3))
def test_random_k_sorted_output_is_strictly_increasing(seed):
    n, k = 60, 5
    arr = _block_rotated(n, k, seed)
    out = list(kheapsort(arr, k))
    assert all(out[i] < out[i + 1] for i in range(len(out) - 1))


# ---------- Output is a permutation of the input ----------

@pytest.mark.parametrize("seed", range(4))
def test_output_is_permutation_of_input(seed):
    n, k = 40, 6
    arr = _block_rotated(n, k, seed)
    out = list(kheapsort(arr, k))
    assert len(out) == len(arr)
    assert sorted(out) == sorted(arr)


def test_output_length_matches_input_length():
    arr = _block_reversed(37, 4)
    assert len(list(kheapsort(arr, 4))) == 37


# ---------- Input is not mutated ----------

def test_input_list_not_mutated():
    arr = _block_reversed(20, 3)
    snapshot = list(arr)
    list(kheapsort(arr, 3))
    assert arr == snapshot


def test_input_not_mutated_with_k_zero():
    arr = [0, 1, 2, 3]
    snapshot = list(arr)
    list(kheapsort(arr, 0))
    assert arr == snapshot


# ---------- Consistency across k for a fixed valid input ----------

@pytest.mark.parametrize("k", [3, 4, 5, 6, 10])
def test_larger_k_than_needed_still_correct(k):
    # Block reversal with max displacement 2 is also valid for any k >= 2.
    arr = _block_reversed(15, 2)
    assert list(kheapsort(arr, k)) == list(range(15))


# ---------- Performance and scale ----------

def test_large_block_reversed_input_correct_and_fast():
    n, k = 20000, 100
    arr = _block_reversed(n, k)
    start = time.perf_counter()
    out = list(kheapsort(arr, k))
    elapsed = time.perf_counter() - start
    assert out == list(range(n))
    assert elapsed < 2.0


def test_large_k_sorted_random_fast():
    n, k = 5000, 50
    arr = _block_rotated(n, k, seed=123)
    start = time.perf_counter()
    out = list(kheapsort(arr, k))
    elapsed = time.perf_counter() - start
    assert out == list(range(n))
    assert elapsed < 2.0


# ---------- Error conditions ----------

def test_non_integer_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([1, 2, 3], "a"))


def test_none_arr_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort(None, 1))


def test_float_k_raises_type_error():
    with pytest.raises(TypeError):
        list(kheapsort([2, 1], 1.5))
