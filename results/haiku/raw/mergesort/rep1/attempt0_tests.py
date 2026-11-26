import random

import pytest

from mergesort import mergesort


# ---------------------------------------------------------------------------
# Basic and edge-case inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([0], [0]),
        ([7], [7]),
        ([-1], [-1]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([1, 1], [1, 1]),
        ([3, 1, 2], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([4, 3, 2, 1], [1, 2, 3, 4]),
        ([5, 1, 4, 2, 3], [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
    ],
    ids=[
        "empty", "one_zero", "one_positive", "one_negative",
        "two_sorted", "two_reversed", "two_equal",
        "three_mixed_a", "three_mixed_b", "three_mixed_c",
        "three_reversed", "four_reversed", "five_mixed",
        "five_sorted", "five_reversed",
    ],
)
def test_small_known_cases(arr, expected):
    assert mergesort(arr) == expected


# ---------------------------------------------------------------------------
# Duplicates
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 2, 2], [2, 2, 2]),
        ([0, 0, 0, 0], [0, 0, 0, 0]),
        ([3, 1, 3, 1], [1, 1, 3, 3]),
        ([5, 5, 1, 5, 1], [1, 1, 5, 5, 5]),
        ([2, 1, 2, 1, 2, 1], [1, 1, 1, 2, 2, 2]),
        ([9, 8, 9, 8, 7, 7], [7, 7, 8, 8, 9, 9]),
    ],
    ids=[
        "all_equal_three", "all_zero", "two_pairs",
        "mixed_dupes", "alternating", "pairs_reversed",
    ],
)
def test_duplicates(arr, expected):
    assert mergesort(arr) == expected


def test_all_equal_large_list_keeps_length():
    arr = [42] * 257
    result = mergesort(arr)
    assert len(result) == 257
    assert result == [42] * 257


# ---------------------------------------------------------------------------
# Ordering patterns
# ---------------------------------------------------------------------------

def test_already_sorted_large():
    arr = list(range(500))
    assert mergesort(arr) == list(range(500))


def test_reverse_sorted_large():
    arr = list(range(499, -1, -1))
    assert mergesort(arr) == list(range(500))


def test_sawtooth_pattern():
    arr = [i % 7 for i in range(50)]
    assert mergesort(arr) == sorted(arr)
    assert mergesort(arr) == [0] * 8 + [1] * 7 + [2] * 7 + [3] * 7 + [4] * 7 + [5] * 7 + [6] * 7


# ---------------------------------------------------------------------------
# Negative numbers, zero, and magnitude boundaries
# ---------------------------------------------------------------------------

def test_negatives_and_positives_mixed():
    assert mergesort([3, -1, 0, -5, 2]) == [-5, -1, 0, 2, 3]


def test_all_negative():
    assert mergesort([-1, -10, -3, -2]) == [-10, -3, -2, -1]


def test_zero_crossing():
    assert mergesort([1, -1, 0, -1, 1]) == [-1, -1, 0, 1, 1]


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([10**18, -10**18], [-10**18, 10**18]),
        ([2**63, -(2**63), 0], [-(2**63), 0, 2**63]),
        ([1, 0, -1, 2**40, -(2**40)], [-(2**40), -1, 0, 1, 2**40]),
    ],
    ids=["large_pair", "int64_boundaries", "large_magnitudes"],
)
def test_large_magnitude_ints(arr, expected):
    assert mergesort(arr) == expected


# ---------------------------------------------------------------------------
# Sizes around recursion and split boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_sizes_around_powers_of_two_reverse(n):
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_sizes_around_powers_of_two_sorted(n):
    arr = list(range(n))
    assert mergesort(arr) == list(range(n))


@pytest.mark.parametrize("n", [3, 5, 7, 9, 101])
def test_odd_length_middle_element_placement(n):
    # The middle element must land exactly in its sorted position.
    arr = list(range(n))
    arr[n // 2], arr[0] = arr[0], arr[n // 2]
    assert mergesort(arr) == list(range(n))


@pytest.mark.parametrize("n", [2, 4, 6, 10, 100])
def test_even_length_split(n):
    arr = list(range(n - 1, -1, -1))
    assert mergesort(arr) == list(range(n))


# ---------------------------------------------------------------------------
# Structural properties
# ---------------------------------------------------------------------------

def test_input_not_mutated():
    data = [5, 2, 9, 1, 5, 6]
    snapshot = list(data)
    mergesort(data)
    assert data == snapshot


def test_returns_list_type():
    assert isinstance(mergesort([3, 1, 2]), list)
    assert isinstance(mergesort([]), list)
    assert isinstance(mergesort([1]), list)


def test_output_length_matches_input():
    arr = [4, 4, 1, 9, 0, -3, 7]
    assert len(mergesort(arr)) == len(arr)


def test_result_is_permutation_of_input():
    arr = [8, -2, 5, 5, 0, 13, -2]
    result = mergesort(arr)
    assert sorted(result) == sorted(arr)
    assert result == [-2, -2, 0, 5, 5, 8, 13]


def test_result_is_nondecreasing():
    arr = [7, 3, 3, 9, 0, -4, 12, 3]
    result = mergesort(arr)
    assert all(result[i] <= result[i + 1] for i in range(len(result) - 1))


def test_idempotent():
    arr = [6, 1, 4, 1, 5, 9, 2]
    once = mergesort(arr)
    assert mergesort(once) == once


def test_sorting_sorted_output_is_stable_for_values():
    arr = [1, 2, 2, 3, 3, 3]
    assert mergesort(arr) == [1, 2, 2, 3, 3, 3]


def test_input_list_not_aliased_for_multi_element_result():
    data = [2, 1]
    result = mergesort(data)
    result.append(99)
    assert data == [2, 1]


# ---------------------------------------------------------------------------
# Seeded randomized checks against sorted()
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
@pytest.mark.parametrize("n", [10, 25, 64, 129])
def test_random_matches_builtin_sorted(seed, n):
    rng = random.Random(seed * 1000 + n)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [11, 12, 13])
def test_random_heavy_duplicates_matches_sorted(seed):
    rng = random.Random(seed)
    arr = [rng.randint(0, 3) for _ in range(200)]
    assert mergesort(arr) == sorted(arr)


def test_random_large_list_within_time():
    rng = random.Random(2024)
    arr = [rng.randint(-10**9, 10**9) for _ in range(2000)]
    assert mergesort(arr) == sorted(arr)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [None, 0, 3.5, object()], ids=["none", "int", "float", "object"])
def test_non_sequence_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        mergesort(bad)
