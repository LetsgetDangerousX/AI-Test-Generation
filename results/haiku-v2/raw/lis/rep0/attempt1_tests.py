import random

import pytest

from lis import lis


def reference_lis(seq):
    """Straightforward O(n^2) dynamic programming oracle (strict increase)."""
    seq = list(seq)
    if not seq:
        return 0
    dp = [1] * len(seq)
    for i in range(len(seq)):
        for j in range(i):
            if seq[j] < seq[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp)


# ---------------------------------------------------------------------------
# Hand-verified cases
# ---------------------------------------------------------------------------

def test_spec_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], 0),
        ([7], 1),
        ([-7], 1),
        ([0], 1),
        ([1, 2], 2),
        ([2, 1], 1),
        ([1, 2, 3, 4, 5], 5),
        ([5, 4, 3, 2, 1], 1),
        ([1, 3, 2, 4], 3),
        ([2, 1, 4, 3], 2),
        ([3, 1, 2], 2),
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
        ([1, 3, 2, 5, 4, 7, 6], 4),
        ([2, 3, 4, 5, 6, 1], 5),
        ([9, 1, 2, 3], 3),
        ([1, 2, 3, 0], 3),
        ([1, 10, 2, 11, 3, 12], 4),
        ([-5, -3, -4, 0, -1], 3),
        ([-1, -2, -3, -4], 1),
        ([2**100, -(2**100), 0], 2),
        ([10**18, 1, 10**18 + 1], 2),
    ],
)
def test_known_cases(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([0.5, 0.1, 0.7, 0.3], 2),
        ([0.25, 0.5, 0.125, 0.75], 3),
    ],
)
def test_float_values(arr, expected):
    assert lis(arr) == expected


def test_tuple_input_is_accepted():
    assert lis((3, 1, 2)) == 2
    assert lis(()) == 0


# ---------------------------------------------------------------------------
# Structured inputs with known answers
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 10, 50, 200])
def test_ascending_sequence_has_full_length(n):
    assert lis(list(range(n))) == n


@pytest.mark.parametrize("n", [1, 2, 3, 10, 50, 200])
def test_descending_sequence_has_length_one(n):
    assert lis(list(range(n, 0, -1))) == 1


@pytest.mark.parametrize("n", [2, 3, 8, 20])
def test_single_element_moved_to_front_or_back(n):
    # Ascending run of n-1 values with one minimum appended at the end.
    arr = list(range(1, n)) + [0]
    assert lis(arr) == n - 1
    # Ascending run with the maximum placed first.
    arr2 = [n + 5] + list(range(n - 1))
    assert lis(arr2) == n - 1


@pytest.mark.parametrize("pairs", [1, 2, 5, 25])
def test_two_interleaved_blocks(pairs):
    # Pattern: low0, high0, low1, high1, ...; the lows are increasing and
    # the highs are increasing, so the LIS takes all lows plus the last high.
    arr = []
    for k in range(pairs):
        arr.append(k)
        arr.append(1000 + k)
    assert lis(arr) == pairs + 1


# ---------------------------------------------------------------------------
# Paths where a new value does NOT replace the stored end of a subsequence
# (the "if" in the implementation is false while length < longest).
#
# For strictly unique inputs (the stated precondition) this path is not
# reachable, so these tests use repeated values. The expected results follow
# strict-increase semantics, which is what the algorithm computes: an equal
# value cannot extend a subsequence.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 1], 1),
        ([2, 2, 2], 1),
        ([1, 2, 2], 2),
        ([1, 2, 2, 3], 3),
        ([1, 2, 2, 2, 3], 3),
        ([3, 1, 2, 2], 2),
        ([1, 3, 2, 2, 4], 3),
        ([5, 5, 1, 2, 2, 3, 3, 4], 4),
    ],
)
def test_repeated_values_use_strict_increase(arr, expected):
    assert lis(arr) == expected


@pytest.mark.parametrize("n", [1, 2, 5, 40])
def test_all_equal_values_have_length_one(n):
    assert lis([7] * n) == 1


@pytest.mark.parametrize("seed", range(60))
def test_matches_reference_on_inputs_with_duplicates(seed):
    rng = random.Random(7000 + seed)
    n = rng.randint(1, 30)
    arr = [rng.randint(0, 6) for _ in range(n)]
    assert lis(arr) == reference_lis(arr)


# ---------------------------------------------------------------------------
# Comparison against an independent oracle (fixed seeds)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(150))
def test_matches_reference_on_random_unique_lists(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 40)
    arr = rng.sample(range(-500, 500), n)
    assert lis(arr) == reference_lis(arr)


@pytest.mark.parametrize("n", range(1, 31))
def test_matches_reference_on_permutations(n):
    rng = random.Random(1000 + n)
    arr = rng.sample(range(n), n)
    assert lis(arr) == reference_lis(arr)


# ---------------------------------------------------------------------------
# Properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(20))
def test_result_bounds(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 30)
    arr = rng.sample(range(-100, 100), n)
    result = lis(arr)
    assert 1 <= result <= n


@pytest.mark.parametrize("seed", range(20))
def test_prefix_lengths_grow_by_zero_or_one(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 25)
    arr = rng.sample(range(-100, 100), n)
    prefix_results = [lis(arr[:k]) for k in range(n + 1)]
    assert prefix_results[0] == 0
    for k in range(1, n + 1):
        step = prefix_results[k] - prefix_results[k - 1]
        assert step in (0, 1)


@pytest.mark.parametrize("seed", range(20))
def test_invariant_under_order_preserving_affine_map(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 25)
    arr = rng.sample(range(-200, 200), n)
    transformed = [3 * x + 7 for x in arr]
    assert lis(transformed) == lis(arr)


@pytest.mark.parametrize("seed", range(20))
def test_lis_times_lds_at_least_n(seed):
    # Erdos-Szekeres: for distinct values, LIS * LDS >= n.
    rng = random.Random(seed)
    n = rng.randint(1, 25)
    arr = rng.sample(range(-200, 200), n)
    lds = reference_lis([-x for x in arr])  # LIS of negated = LDS of original
    assert lis(arr) * lds >= n


@pytest.mark.parametrize("seed", range(10))
def test_input_is_not_mutated(seed):
    rng = random.Random(seed)
    arr = rng.sample(range(-50, 50), 15)
    snapshot = list(arr)
    lis(arr)
    assert arr == snapshot


def test_repeated_calls_are_independent():
    arr_a = [4, 1, 5, 3, 7, 6, 2]
    arr_b = [1, 2, 3, 4, 5]
    assert lis(arr_a) == 3
    assert lis(arr_b) == 5
    assert lis(arr_a) == 3
    assert lis(arr_b) == 5


# ---------------------------------------------------------------------------
# Scale (must remain fast)
# ---------------------------------------------------------------------------

def test_large_ascending_input():
    assert lis(list(range(500))) == 500


def test_large_descending_input():
    assert lis(list(range(500, 0, -1))) == 1


def test_large_random_input_matches_reference():
    rng = random.Random(4242)
    arr = rng.sample(range(-10000, 10000), 300)
    assert lis(arr) == reference_lis(arr)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [None, 5, 3.14, object()])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        lis(bad)
