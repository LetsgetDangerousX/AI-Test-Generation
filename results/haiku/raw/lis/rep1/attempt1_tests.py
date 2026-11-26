import random

import pytest

from lis import lis


def brute_force_lis(seq):
    """Reference O(n^2) implementation used to cross-check lis().

    Computes the length of the longest strictly increasing subsequence.
    """
    seq = list(seq)
    n = len(seq)
    if n == 0:
        return 0
    dp = [1] * n
    for i in range(n):
        for j in range(i):
            if seq[j] < seq[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp)


# ---------------------------------------------------------------------------
# Spec example and hand-verified cases
# ---------------------------------------------------------------------------

def test_spec_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], 0),
        ([7], 1),
        ([1, 2], 2),
        ([2, 1], 1),
        ([1, 2, 3, 4, 5], 5),
        ([5, 4, 3, 2, 1], 1),
        ([10, 20, 30, 5, 6, 7, 8], 4),
        ([3, 4, 1, 2], 2),
        ([1, 2, 3, 0, 4, 5], 5),
        ([2, 5, 3, 7, 4, 8, 6], 4),
        ([-5, -3, -4, 0, -1, 2], 4),
        ([1, 3, 2, 5, 4, 7, 6], 4),
        ([6, 7, 8, 9, 1, 2, 3, 4, 5], 5),
        ([1, 2, 3, 100, 0, -1], 4),
        ([9, 1, 2, 3, 0], 3),
        ([10**12, -(10**12), 0], 2),
    ],
    ids=[
        "empty",
        "single",
        "two_ascending",
        "two_descending",
        "ascending_five",
        "descending_five",
        "replace_then_extend",
        "pair_then_pair",
        "dip_in_middle",
        "mixed_seven",
        "negatives",
        "zigzag",
        "rotated",
        "peak_then_drop",
        "best_not_at_start_or_end",
        "huge_magnitudes",
    ],
)
def test_known_values(arr, expected):
    assert lis(arr) == expected


# ---------------------------------------------------------------------------
# Structural edge cases
# ---------------------------------------------------------------------------

def test_long_strictly_ascending_returns_length():
    arr = list(range(50))
    assert lis(arr) == 50


def test_long_strictly_descending_returns_one():
    arr = list(range(50, 0, -1))
    assert lis(arr) == 1


def test_single_element_at_each_position_of_otherwise_descending_run():
    # Insert a large value at the front of a descending run; LIS stays 1
    # for the run, plus one for the extra element if it is smaller at end.
    assert lis([100, 9, 8, 7, 6]) == 1
    assert lis([9, 8, 7, 6, 100]) == 2


def test_all_negative_ascending():
    assert lis([-10, -9, -8, -7]) == 4


def test_extreme_integers():
    big = 10**18
    assert lis([-big, 0, big]) == 3
    assert lis([big, 0, -big]) == 1


def test_tuple_input_matches_list_input():
    arr = [4, 1, 5, 3, 7, 6, 2]
    assert lis(tuple(arr)) == lis(arr) == 3


def test_range_input():
    assert lis(range(10)) == 10
    assert lis(range(10, 0, -1)) == 1


def test_input_not_mutated():
    arr = [4, 1, 5, 3, 7, 6, 2]
    snapshot = list(arr)
    lis(arr)
    assert arr == snapshot


def test_repeated_call_is_deterministic():
    arr = [2, 5, 3, 7, 4, 8, 6]
    first = lis(arr)
    for _ in range(5):
        assert lis(arr) == first == 4


# ---------------------------------------------------------------------------
# Candidate values that do not improve the current tail
# (a new value that fits at length k+1 but is not smaller than the existing
# tail at k+1 must leave the tails unchanged). With unique inputs (the
# precondition) this path is not reachable, so these cases use repeated
# values to exercise it. Expected values are strict-increase LIS.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 2], 1),
        ([5, 5, 5], 1),
        ([1, 2, 2, 3], 3),
        ([3, 1, 3, 2, 3], 3),
        ([1, 2, 2, 2, 2], 2),
        ([4, 4, 1, 4, 4], 2),
        ([1, 1, 2, 2, 3, 3], 3),
    ],
)
def test_repeated_values_do_not_extend_strict_increase(arr, expected):
    assert lis(arr) == expected
    assert lis(arr) == brute_force_lis(arr)


@pytest.mark.parametrize("seed", range(20))
def test_matches_brute_force_on_seeded_inputs_with_repeats(seed):
    rng = random.Random(5000 + seed)
    n = rng.randint(1, 30)
    arr = [rng.randint(0, 6) for _ in range(n)]
    assert lis(arr) == brute_force_lis(arr)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [None, 5, 3.14])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        lis(bad)


# ---------------------------------------------------------------------------
# Cross-check against brute force on seeded random inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 13, 21, 34, 55])
def test_matches_brute_force_on_random_unique_ints(n):
    rng = random.Random(1000 + n)
    arr = rng.sample(range(-10 * n, 10 * n), n)
    assert lis(arr) == brute_force_lis(arr)


@pytest.mark.parametrize("seed", range(25))
def test_matches_brute_force_on_random_permutations(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 40)
    arr = list(range(n))
    rng.shuffle(arr)
    assert lis(arr) == brute_force_lis(arr)


@pytest.mark.parametrize("seed", range(10))
def test_result_bounded_by_length(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 60)
    arr = rng.sample(range(-500, 500), n)
    result = lis(arr)
    assert 0 <= result <= len(arr)
    if arr:
        assert result >= 1
    else:
        assert result == 0
