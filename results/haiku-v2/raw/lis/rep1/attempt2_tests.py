import random

import pytest

from lis import lis


def brute_force_lis(seq):
    """Reference O(n^2) implementation used to cross-check lis()."""
    seq = list(seq)
    if not seq:
        return 0
    best = [1] * len(seq)
    for i in range(len(seq)):
        for j in range(i):
            if seq[j] < seq[i] and best[j] + 1 > best[i]:
                best[i] = best[j] + 1
    return max(best)


# ---------------------------------------------------------------------------
# Spec example and hand-verified cases
# ---------------------------------------------------------------------------

def test_spec_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([3, 10, 2, 1, 20], 3),
        ([50, 3, 10, 7, 40, 80], 4),
        ([1, 3, 2, 4], 3),
        ([-5, -3, 0, 2], 4),
        ([2, 5, 3, 7, 11, 8, 10, 13, 6], 6),
    ],
)
def test_known_examples(arr, expected):
    assert lis(arr) == expected


# ---------------------------------------------------------------------------
# Empty and single-element boundaries
# ---------------------------------------------------------------------------

def test_empty_list_returns_zero():
    assert lis([]) == 0


def test_empty_tuple_returns_zero():
    assert lis(()) == 0


@pytest.mark.parametrize("value", [0, 1, -1, 42, 10**9, -(10**9)])
def test_single_element_returns_one(value):
    assert lis([value]) == 1


# ---------------------------------------------------------------------------
# Two-element cases
# ---------------------------------------------------------------------------

def test_two_increasing_elements():
    assert lis([1, 2]) == 2


def test_two_decreasing_elements():
    assert lis([2, 1]) == 1


def test_two_elements_with_negatives_increasing():
    assert lis([-2, -1]) == 2


def test_two_elements_with_negatives_decreasing():
    assert lis([-1, -2]) == 1


# ---------------------------------------------------------------------------
# Fully ordered sequences
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [3, 5, 10, 50, 200])
def test_strictly_increasing_returns_length(n):
    assert lis(list(range(n))) == n


@pytest.mark.parametrize("n", [3, 5, 10, 50, 200])
def test_strictly_decreasing_returns_one(n):
    assert lis(list(range(n, 0, -1))) == 1


def test_increasing_with_negative_values():
    assert lis(list(range(-10, 10))) == 20


def test_increasing_large_magnitude_values():
    arr = [-(10**12), -(10**9), 0, 10**9, 10**12]
    assert lis(arr) == 5


def test_decreasing_large_magnitude_values():
    arr = [10**12, 10**9, 0, -(10**9), -(10**12)]
    assert lis(arr) == 1


# ---------------------------------------------------------------------------
# Structural cases where a naive greedy approach fails
# ---------------------------------------------------------------------------

def test_greedy_wrong_choice_is_not_taken():
    # Taking 1, 5 greedily would stop at 2; the true chain is 1, 2, 3, 4.
    arr = [1, 5, 2, 3, 4]
    assert lis(arr) == 4


def test_replacement_of_tail_gives_longer_later_chain():
    # Tails must be replaced by smaller values to allow a longer chain later
    arr = [10, 20, 1, 2, 3, 4]
    assert lis(arr) == 4


def test_big_value_then_run_of_small_values():
    arr = [100, 1, 2, 3, 4, 5]
    assert lis(arr) == 5


def test_small_value_at_start_does_not_block_longer_chain():
    arr = [0, 10, 11, 12, 13]
    assert lis(arr) == 5


def test_zigzag_sequence():
    arr = [1, 3, 2, 5, 4, 7, 6, 9, 8]
    assert lis(arr) == 5


def test_longest_chain_at_end():
    arr = [9, 8, 7, 1, 2, 3, 4, 5]
    assert lis(arr) == 5


def test_longest_chain_in_middle_with_noise():
    # Chain 1, 2, 3, 4, 5, 6 is the longest; 50, 40, 30 and 0 cannot extend it.
    arr = [50, 40, 1, 2, 30, 3, 4, 5, 6, 0]
    assert lis(arr) == 6


def test_alternating_big_small_blocks():
    arr = [1, 100, 2, 101, 3, 102]
    assert lis(arr) == 4


def test_result_is_not_just_first_or_last_element():
    arr = [5, 1, 2, 3, 0]
    assert lis(arr) == 3


# ---------------------------------------------------------------------------
# Permutations of range(n) with known answers
# ---------------------------------------------------------------------------

def test_reverse_permutation_of_five():
    assert lis([4, 3, 2, 1, 0]) == 1


def test_identity_permutation_of_five():
    assert lis([0, 1, 2, 3, 4]) == 5


def test_permutation_with_two_disjoint_chains():
    arr = [2, 0, 3, 1, 5, 4]
    assert lis(arr) == 3


# ---------------------------------------------------------------------------
# Repeated values (outside the stated precondition, but the strict
# "increasing" semantics are well defined: an equal value never extends
# a chain, while a strictly larger value later in the sequence still can)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([5, 5], 1),
        ([2, 2, 2], 1),
        ([1, 3, 3, 4], 3),
        ([1, 1, 2, 2, 3, 3], 3),
        # Strict chain 1, 2, 3 at indices 1, 3, 4 exists.
        ([3, 1, 3, 2, 3], 3),
        # Strict chain 1, 2, 3 at indices 0, 1, 4 (or 2, 3, 4).
        ([1, 2, 1, 2, 3], 3),
        # Equal values interleaved with a strictly longer chain.
        ([2, 2, 1, 3, 3, 4], 3),
    ],
)
def test_equal_values_do_not_extend_chain(arr, expected):
    assert lis(arr) == expected


# ---------------------------------------------------------------------------
# Input types and behavior
# ---------------------------------------------------------------------------

def test_accepts_tuple():
    assert lis((4, 1, 5, 3, 7, 6, 2)) == 3


def test_accepts_range_object():
    assert lis(range(0, 12)) == 12


def test_does_not_mutate_input_list():
    arr = [4, 1, 5, 3, 7, 6, 2]
    original = list(arr)
    lis(arr)
    assert arr == original


def test_does_not_mutate_input_tuple():
    arr = (4, 1, 5, 3, 7, 6, 2)
    result = lis(arr)
    assert arr == (4, 1, 5, 3, 7, 6, 2)
    assert result == 3


def test_return_type_is_int():
    assert type(lis([3, 1, 2])) is int


def test_repeated_calls_are_independent():
    arr = [4, 1, 5, 3, 7, 6, 2]
    first = lis(arr)
    second = lis(arr)
    assert first == second == 3


def test_different_calls_do_not_share_state():
    assert lis([1, 2, 3, 4]) == 4
    assert lis([4, 3, 2, 1]) == 1
    assert lis([]) == 0
    assert lis([2]) == 1


# ---------------------------------------------------------------------------
# Randomized cross-check against brute force (fixed seeds)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", range(25))
def test_random_permutations_match_brute_force(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 30)
    arr = list(range(n))
    rng.shuffle(arr)
    assert lis(arr) == brute_force_lis(arr)


@pytest.mark.parametrize("seed", range(15))
def test_random_distinct_values_match_brute_force(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(1, 40)
    arr = rng.sample(range(-500, 500), n)
    assert lis(arr) == brute_force_lis(arr)


@pytest.mark.parametrize("seed", range(5))
def test_random_larger_input_matches_brute_force(seed):
    rng = random.Random(5000 + seed)
    arr = rng.sample(range(10**6), 200)
    assert lis(arr) == brute_force_lis(arr)


# ---------------------------------------------------------------------------
# Performance sanity (must finish well under 3 seconds)
# ---------------------------------------------------------------------------

def test_large_increasing_input():
    n = 500
    assert lis(list(range(n))) == n


def test_large_decreasing_input():
    n = 500
    assert lis(list(range(n, 0, -1))) == 1


def test_large_random_input_matches_brute_force():
    rng = random.Random(777)
    arr = rng.sample(range(10**6), 400)
    assert lis(arr) == brute_force_lis(arr)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        lis(None)


@pytest.mark.parametrize("bad", [5, 3.14, object()])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        lis(bad)
