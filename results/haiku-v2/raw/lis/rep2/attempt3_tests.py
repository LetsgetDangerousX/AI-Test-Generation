import itertools
import random

import pytest

from lis import lis


def reference_lis(seq):
    """Simple O(n^2) reference implementation used as an oracle."""
    seq = list(seq)
    if not seq:
        return 0
    best = [1] * len(seq)
    for i in range(len(seq)):
        for j in range(i):
            if seq[j] < seq[i] and best[j] + 1 > best[i]:
                best[i] = best[j] + 1
    return max(best)


def brute_force_lis(seq):
    """Exponential oracle: check every subsequence. Only for tiny inputs."""
    seq = list(seq)
    n = len(seq)
    best = 0
    for mask in range(1 << n):
        picked = [seq[i] for i in range(n) if mask & (1 << i)]
        if all(picked[k] < picked[k + 1] for k in range(len(picked) - 1)):
            best = max(best, len(picked))
    return best


# ---------- Spec example and classic cases ----------

def test_spec_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
        ([1, 10, 2, 9, 3, 8, 4, 7, 5, 6], 6),
        ([1, 3, 2, 4], 3),
        ([3, 1, 2], 2),
        ([2, 1], 1),
        ([-5, -3, -1, 0, 2], 5),
    ],
)
def test_known_cases(arr, expected):
    assert lis(arr) == expected


# ---------- Edge cases ----------

def test_empty_list_returns_zero():
    assert lis([]) == 0


def test_single_element_returns_one():
    assert lis([7]) == 1


def test_single_negative_element_returns_one():
    assert lis([-42]) == 1


def test_two_elements_increasing():
    assert lis([1, 2]) == 2


def test_two_elements_decreasing():
    assert lis([2, 1]) == 1


def test_strictly_increasing_sequence():
    assert lis([1, 2, 3, 4, 5]) == 5


def test_strictly_decreasing_sequence():
    assert lis([5, 4, 3, 2, 1]) == 1


def test_all_elements_are_lis_when_sorted_ascending_large():
    assert lis(list(range(1000))) == 1000


def test_descending_large_returns_one():
    assert lis(list(range(1000, 0, -1))) == 1


def test_descending_block_then_ascending_block():
    arr = list(range(50, 0, -1)) + list(range(51, 101))
    assert lis(arr) == 51


def test_ascending_block_then_descending_block():
    # 1..50 is increasing; the descending block 100..51 contributes only one
    # element to any increasing subsequence, and that element (51 or larger)
    # is greater than 50, so the answer is 50 + 1 = 51.
    arr = list(range(1, 51)) + list(range(100, 50, -1))
    assert lis(arr) == 51


def test_ascending_block_then_smaller_descending_block():
    # Descending block below the ascending block cannot extend it.
    arr = list(range(51, 101)) + list(range(50, 0, -1))
    assert lis(arr) == 50


# ---------- Replacement / patience-sorting paths ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 3, 5, 4], 3),          # val 4 replaces end of length-3 slot
        ([1, 2, 10, 3], 3),         # val 3 replaces end of length-3 slot
        ([1, 2, 10, 3, 4], 4),      # replacement then extension
        ([2, 3, 1, 4], 3),          # new smaller start, then extension
        ([5, 6, 1, 2, 3], 3),       # low run overtakes earlier start
        ([4, 5, 6, 3, 7], 4),       # 3 replaces nothing useful, 7 extends
        ([10, 20, 1, 2, 3, 4], 4),  # lower run wins after taller prefix
        ([3, 4, 5, 1, 2], 3),       # earlier prefix keeps longest
    ],
)
def test_replacement_paths(arr, expected):
    assert lis(arr) == expected
    assert lis(arr) == reference_lis(arr)


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 3, 2, 4], 3),          # 2 replaces 3 in the length-2 slot
        ([1, 5, 2, 6, 3, 7], 4),    # repeated replacements keep tails minimal
        ([2, 5, 3, 7, 11, 8, 10], 5),
    ],
)
def test_replacement_keeps_minimal_tails(arr, expected):
    assert lis(arr) == expected
    assert lis(arr) == reference_lis(arr)


# NOTE: For unique inputs (the specified precondition), the branch where the
# `if` on line 12 is false (length < longest and val >= arr[ends[length + 1]])
# is unreachable: the tails arr[ends[1]] < arr[ends[2]] < ... are strictly
# increasing, and length is the largest j with tail_j < val, so
# tail_{length+1} > val whenever length < longest. That branch is only reached
# when a value equals an existing tail, i.e. when the uniqueness precondition
# is violated. The duplicate-value tests below exercise it and check that the
# result is the strict LIS length, which is what the algorithm computes.


# ---------- Duplicate values (outside precondition; strict LIS semantics) ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 2], 1),
        ([3, 3, 3], 1),
        ([1, 3, 3], 2),             # val 3 equals tail of length-2 slot: branch false
        ([5, 5, 5, 6], 2),
        ([1, 2, 2, 3], 3),
        ([1, 3, 2, 3], 3),          # strict LIS is 1, 2, 3
        ([4, 4, 1, 4, 2, 4, 3], 3), # strict LIS is 1, 2, 3
    ],
)
def test_duplicate_values_give_strict_lis(arr, expected):
    assert lis(arr) == expected
    assert lis(arr) == reference_lis(arr)


@pytest.mark.parametrize("seed", range(15))
def test_duplicate_values_match_reference_random(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(1, 40)
    arr = rng.choices(range(8), k=n)
    assert lis(arr) == reference_lis(arr)


# ---------- Boundary values ----------

def test_large_magnitude_values():
    arr = [10**18, -(10**18), 0, 10**18 - 1, 10**17]
    assert lis(arr) == reference_lis(arr)
    assert lis(arr) == 3


def test_negative_values_only_increasing():
    assert lis([-10, -9, -8, -7]) == 4


def test_min_then_max_values():
    assert lis([5, 1, 9]) == 2


def test_max_element_at_start_does_not_extend():
    assert lis([100, 1, 2, 3]) == 3


def test_min_element_at_end_does_not_extend():
    assert lis([1, 2, 3, -100]) == 3


def test_zero_crossing_sequence():
    assert lis([-1, 0, 1]) == 3
    assert lis([1, 0, -1]) == 1


# ---------- Input type handling ----------

def test_tuple_input():
    assert lis((4, 1, 5, 3, 7, 6, 2)) == 3


def test_range_input():
    assert lis(range(7)) == 7


def test_multi_element_generator_input_raises_type_error():
    # The implementation indexes its input, so a generator (not a sequence)
    # is rejected once the second element is processed.
    with pytest.raises(TypeError):
        lis(x for x in [4, 1, 5, 3, 7, 6, 2])


def test_input_is_not_mutated():
    arr = [4, 1, 5, 3, 7, 6, 2]
    original = list(arr)
    lis(arr)
    assert arr == original


def test_repeated_calls_are_independent():
    arr = [4, 1, 5, 3, 7, 6, 2]
    assert lis(arr) == 3
    assert lis(arr) == 3
    assert lis([1, 2, 3]) == 3
    assert lis([]) == 0


# ---------- Invariants ----------

@pytest.mark.parametrize("shift", [1, -1, 1000, -1000, 10**9])
def test_shift_invariance(shift):
    arr = [10, 9, 2, 5, 3, 7, 101, 18]
    assert lis([x + shift for x in arr]) == lis(arr)


def test_scaling_by_positive_constant_invariance():
    arr = [4, 1, 5, 3, 7, 6, 2]
    assert lis([x * 3 for x in arr]) == lis(arr)


def test_result_bounded_by_length():
    arr = [3, 7, 1, 8, 2, 9, 4]
    result = lis(arr)
    assert 1 <= result <= len(arr)


def test_result_at_least_one_for_nonempty():
    arr = [5, 4, 3]
    assert lis(arr) >= 1


def test_appending_larger_element_increases_by_one():
    arr = [4, 1, 5, 3, 7, 6, 2]
    assert lis(arr + [max(arr) + 1]) == lis(arr) + 1


def test_appending_smaller_than_all_does_not_increase_when_lis_is_full():
    arr = [1, 2, 3, 4]
    assert lis(arr + [0]) == 4


def test_prefix_result_is_monotone_non_decreasing():
    arr = [4, 1, 5, 3, 7, 6, 2, 8, 0, 9]
    results = [lis(arr[:k]) for k in range(len(arr) + 1)]
    assert all(results[k] <= results[k + 1] for k in range(len(results) - 1))
    assert results[-1] == lis(arr)


# ---------- Exhaustive small oracles ----------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_all_permutations_match_brute_force(n):
    for perm in itertools.permutations(range(n)):
        assert lis(perm) == brute_force_lis(perm), perm


@pytest.mark.parametrize("n", [3, 4, 5, 6])
def test_all_permutations_match_brute_force_on_shuffled_values(n):
    values = [v * 3 - 7 for v in range(n)]
    for perm in itertools.permutations(values):
        assert lis(perm) == brute_force_lis(perm), perm


@pytest.mark.parametrize("n", [7, 8])
def test_all_permutations_match_reference_on_shuffled_values(n):
    values = [v * 3 - 7 for v in range(n)]
    for perm in itertools.permutations(values):
        assert lis(perm) == reference_lis(perm), perm


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_all_small_multisets_match_brute_force(n):
    for arr in itertools.product(range(3), repeat=n):
        assert lis(arr) == brute_force_lis(arr), arr


# ---------- Randomized comparison against reference (fixed seed) ----------

@pytest.mark.parametrize("seed", range(25))
def test_matches_reference_on_random_unique_sequences(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 60)
    arr = rng.sample(range(-1000, 1000), n)
    assert lis(arr) == reference_lis(arr)


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20, 40])
def test_matches_reference_for_fixed_size_permutations(n):
    rng = random.Random(n * 7919)
    arr = list(range(n))
    rng.shuffle(arr)
    assert lis(arr) == reference_lis(arr)


# ---------- Error conditions ----------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        lis(None)


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        lis(5)
