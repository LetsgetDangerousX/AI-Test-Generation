import itertools
import random

import pytest

from kth import kth


def _ref(arr, k):
    """Reference implementation: the spec says kth(arr, k) == sorted(arr)[k]."""
    return sorted(arr)[k]


# ---------------------------------------------------------------------------
# Hand-picked known values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr,k,expected",
    [
        ([5], 0, 5),
        ([1, 2], 0, 1),
        ([1, 2], 1, 2),
        ([2, 1], 0, 1),
        ([2, 1], 1, 2),
        ([3, 1, 2], 0, 1),
        ([3, 1, 2], 1, 2),
        ([3, 1, 2], 2, 3),
        ([7, 10, 4, 3, 20, 15], 0, 3),
        ([7, 10, 4, 3, 20, 15], 1, 4),
        ([7, 10, 4, 3, 20, 15], 2, 7),
        ([7, 10, 4, 3, 20, 15], 3, 10),
        ([7, 10, 4, 3, 20, 15], 4, 15),
        ([7, 10, 4, 3, 20, 15], 5, 20),
        ([-3, -1, -2], 0, -3),
        ([-3, -1, -2], 1, -2),
        ([-3, -1, -2], 2, -1),
        ([0, 0, 0], 0, 0),
        ([0, 0, 0], 1, 0),
        ([0, 0, 0], 2, 0),
        ([4, 4, 4, 4], 3, 4),
        ([1, 1, 2, 2, 3, 3], 0, 1),
        ([1, 1, 2, 2, 3, 3], 1, 1),
        ([1, 1, 2, 2, 3, 3], 2, 2),
        ([1, 1, 2, 2, 3, 3], 3, 2),
        ([1, 1, 2, 2, 3, 3], 4, 3),
        ([1, 1, 2, 2, 3, 3], 5, 3),
        ([2, 2, 1, 1], 0, 1),
        ([2, 2, 1, 1], 2, 2),
        ([2, 2, 1, 1], 3, 2),
        ([5, 5, 5, 1], 0, 1),
        ([5, 5, 5, 1], 1, 5),
        ([5, 5, 5, 1], 3, 5),
        ([1, 5, 5, 5], 1, 5),
        ([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], 0, 0),
        ([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], 9, 9),
        ([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], 4, 4),
        (list(range(1, 11)), 0, 1),
        (list(range(1, 11)), 9, 10),
        (list(range(1, 11)), 6, 7),
        ([10**9, -(10**9), 0], 0, -(10**9)),
        ([10**9, -(10**9), 0], 2, 10**9),
    ],
)
def test_known_values(arr, k, expected):
    assert kth(arr, k) == expected


# ---------------------------------------------------------------------------
# Single-element and boundary positions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value", [-7, 0, 1, 42])
def test_single_element_list_returns_that_element(value):
    assert kth([value], 0) == value


@pytest.mark.parametrize("n", [2, 3, 5, 10, 51])
def test_minimum_at_k_zero_for_distinct_shuffled_values(n):
    arr = list(range(n))
    random.Random(n).shuffle(arr)
    assert kth(arr, 0) == 0


@pytest.mark.parametrize("n", [2, 3, 5, 10, 51])
def test_maximum_at_last_index_for_distinct_shuffled_values(n):
    arr = list(range(n))
    random.Random(n + 1000).shuffle(arr)
    assert kth(arr, n - 1) == n - 1


@pytest.mark.parametrize("n", [1, 2, 3, 8, 33])
def test_median_of_consecutive_integers(n):
    arr = list(range(n))
    random.Random(n * 7).shuffle(arr)
    assert kth(arr, (n - 1) // 2) == (n - 1) // 2


# ---------------------------------------------------------------------------
# Input ordering patterns
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 5, 20, 120])
def test_sorted_ascending_all_k(n):
    arr = list(range(n))
    for k in range(n):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 5, 20, 120])
def test_sorted_descending_all_k(n):
    arr = list(range(n - 1, -1, -1))
    for k in range(n):
        assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 5, 20])
def test_all_equal_values_all_k(n):
    arr = [13] * n
    for k in range(n):
        assert kth(arr, k) == 13


@pytest.mark.parametrize("n", [1, 2, 5, 20])
def test_two_valued_list_all_k(n):
    arr = [0, 1] * (n // 2) + ([0] if n % 2 else [])
    for k in range(n):
        assert kth(arr, k) == _ref(arr, k)


# ---------------------------------------------------------------------------
# Exhaustive small inputs (catches off-by-one errors in partition logic)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_all_permutations_of_distinct_values(n):
    for perm in itertools.permutations(range(n)):
        arr = list(perm)
        for k in range(n):
            assert kth(arr, k) == k


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_all_arrays_with_values_in_three_levels(n):
    for combo in itertools.product(range(3), repeat=n):
        arr = list(combo)
        for k in range(n):
            assert kth(arr, k) == _ref(arr, k), (arr, k)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_all_arrays_with_negative_and_positive_values(n):
    values = [-2, -1, 0, 1, 2]
    for combo in itertools.product(values, repeat=n):
        arr = list(combo)
        for k in range(n):
            assert kth(arr, k) == _ref(arr, k), (arr, k)


# ---------------------------------------------------------------------------
# Seeded randomized comparison against sorted(arr)[k]
# ---------------------------------------------------------------------------

def test_random_small_arrays_with_duplicates_match_reference():
    rng = random.Random(20240601)
    for _ in range(400):
        n = rng.randint(1, 40)
        arr = [rng.randint(-15, 15) for _ in range(n)]
        k = rng.randrange(n)
        assert kth(arr, k) == _ref(arr, k), (arr, k)


def test_random_distinct_arrays_match_reference():
    rng = random.Random(777)
    for _ in range(300):
        n = rng.randint(1, 60)
        arr = rng.sample(range(-1000, 1000), n)
        k = rng.randrange(n)
        assert kth(arr, k) == _ref(arr, k), (arr, k)


def test_random_arrays_every_k_match_reference():
    rng = random.Random(4242)
    for _ in range(40):
        n = rng.randint(1, 30)
        arr = [rng.randint(0, 9) for _ in range(n)]
        for k in range(n):
            assert kth(arr, k) == _ref(arr, k), (arr, k)


def test_random_large_array_sampled_k_match_reference():
    rng = random.Random(99)
    arr = [rng.randint(-10**6, 10**6) for _ in range(5000)]
    expected_sorted = sorted(arr)
    for k in [0, 1, 17, 1234, 2499, 2500, 3777, 4998, 4999]:
        assert kth(arr, k) == expected_sorted[k]


def test_random_large_array_with_heavy_duplicates():
    rng = random.Random(31337)
    arr = [rng.randint(0, 4) for _ in range(3000)]
    expected_sorted = sorted(arr)
    for k in [0, 500, 1000, 1500, 2000, 2999]:
        assert kth(arr, k) == expected_sorted[k]


# ---------------------------------------------------------------------------
# Result is always an element of the input
# ---------------------------------------------------------------------------

def test_result_is_member_of_input():
    rng = random.Random(5)
    for _ in range(100):
        n = rng.randint(1, 25)
        arr = [rng.randint(-50, 50) for _ in range(n)]
        k = rng.randrange(n)
        assert kth(arr, k) in arr


def test_result_is_an_int():
    assert isinstance(kth([3, 1, 2], 1), int)


# ---------------------------------------------------------------------------
# Input is not mutated
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr,k",
    [
        ([3, 1, 2], 0),
        ([7, 10, 4, 3, 20, 15], 3),
        ([5, 5, 5, 1], 2),
        (list(range(50, 0, -1)), 24),
    ],
)
def test_input_list_is_not_mutated(arr, k):
    original = list(arr)
    kth(arr, k)
    assert arr == original


def test_repeated_calls_on_same_list_are_consistent():
    arr = [9, 2, 7, 4, 4, 1]
    first = [kth(arr, k) for k in range(len(arr))]
    second = [kth(arr, k) for k in range(len(arr))]
    assert first == second == sorted(arr)


# ---------------------------------------------------------------------------
# Error conditions (outside the precondition 0 <= k < len(arr))
# ---------------------------------------------------------------------------

def test_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize(
    "arr",
    [
        [1],
        [1, 2],
        [3, 1, 2],
        [5, 5, 5],
        [9, 8, 7, 6, 5],
    ],
)
def test_k_equal_to_length_raises_index_error(arr):
    with pytest.raises(IndexError):
        kth(arr, len(arr))


# ---------------------------------------------------------------------------
# Performance sanity (must finish quickly)
# ---------------------------------------------------------------------------

def test_moderately_large_sorted_input_completes_correctly():
    arr = list(range(150))
    assert kth(arr, 0) == 0
    assert kth(arr, 75) == 75
    assert kth(arr, 149) == 149
