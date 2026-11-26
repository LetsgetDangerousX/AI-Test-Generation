import itertools
import random

import pytest

from lis import lis


def _reference_lis(seq):
    """Simple O(n^2) dynamic-programming oracle for strictly increasing subsequences."""
    n = len(seq)
    if n == 0:
        return 0
    best = [1] * n
    for i in range(n):
        for j in range(i):
            if seq[j] < seq[i] and best[j] + 1 > best[i]:
                best[i] = best[j] + 1
    return max(best)


# ---------------------------------------------------------------------------
# Basic and empty inputs
# ---------------------------------------------------------------------------

def test_empty_list_returns_zero():
    assert lis([]) == 0


def test_empty_tuple_returns_zero():
    assert lis(()) == 0


def test_single_element_returns_one():
    assert lis([42]) == 1


def test_single_negative_element_returns_one():
    assert lis([-7]) == 1


def test_single_zero_returns_one():
    assert lis([0]) == 1


def test_two_elements_increasing():
    assert lis([1, 2]) == 2


def test_two_elements_decreasing():
    assert lis([2, 1]) == 1


def test_return_type_is_int_not_bool():
    result = lis([3, 1, 2])
    assert type(result) is int


# ---------------------------------------------------------------------------
# Spec example and known hand-verified cases
# ---------------------------------------------------------------------------

def test_spec_example():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3, 4, 5], 5),
        ([5, 4, 3, 2, 1], 1),
        ([3, 1, 2], 2),
        ([2, 1, 3], 2),
        ([1, 3, 2, 4], 3),
        ([2, 4, 1, 3], 2),
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15], 6),
        ([1, 100, 2, 99, 3, 98], 4),
        ([-5, -3, -4, 0], 3),
        ([-1, -2, -3, -4], 1),
        ([10**18, -(10**18), 0, 10**18 + 1], 3),
        ([7, 1, 8, 2, 9, 3], 3),
        ([1, 2, 3, 0, 4, 5], 5),
        ([5, 1, 2, 3, 4], 4),
        ([1, 2, 3, 4, 0], 4),
        ([2, 3, 4, 5, 1], 4),
        ([10, 20, 5, 6, 7], 3),
        ([2, 5, 3, 7, 11, 8, 10, 13, 6], 6),
    ],
    ids=[
        "sorted_ascending",
        "sorted_descending",
        "three_elements_min_in_middle",
        "three_elements_max_first",
        "one_swap_four_elements",
        "two_pairs_interleaved",
        "classic_wikipedia_like",
        "classic_wikipedia_example_6",
        "zigzag_interleaved",
        "negatives_mixed_with_zero",
        "all_negative_decreasing",
        "huge_ints",
        "interleaved_two_runs",
        "outlier_in_middle_breaks_chain",
        "run_after_smaller_head",
        "one_small_appended_at_end",
        "one_small_prepended_at_start",
        "two_runs_later_run_wins",
        "clrs_style_example",
    ],
)
def test_known_cases(arr, expected):
    assert lis(arr) == expected


def test_last_element_is_smallest_does_not_extend():
    assert lis([1, 2, 3, 4, 0]) == 4


def test_first_element_is_largest_does_not_extend():
    assert lis([9, 1, 2, 3]) == 3


def test_replacement_of_tail_keeps_best_chain():
    # 2 replaces 3 as the best length-1 tail, then 3 extends it.
    assert lis([3, 2, 4, 5]) == 3


def test_smaller_value_does_not_shorten_existing_chain():
    # Later small values must not reduce the length already achieved.
    assert lis([1, 2, 3, 0, -1, -2]) == 3


# ---------------------------------------------------------------------------
# Boundary and structural cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50, 200])
def test_strictly_increasing_range_returns_length(n):
    assert lis(list(range(n))) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50, 200])
def test_strictly_decreasing_range_returns_one(n):
    assert lis(list(range(n, 0, -1))) == 1


def test_large_increasing_input_fast_and_correct():
    assert lis(list(range(1000))) == 1000


def test_large_decreasing_input_fast_and_correct():
    assert lis(list(range(1000, 0, -1))) == 1


@pytest.mark.parametrize("shift", [-10**9, -1, 0, 1, 10**9])
def test_shift_invariance(shift):
    arr = [4, 1, 5, 3, 7, 6, 2]
    shifted = [v + shift for v in arr]
    assert lis(shifted) == 3


@pytest.mark.parametrize("scale", [1, 2, 3, 10])
def test_positive_scale_invariance(scale):
    arr = [10, 9, 2, 5, 3, 7, 101, 18]
    scaled = [v * scale for v in arr]
    assert lis(scaled) == 4


def test_negation_gives_longest_decreasing_subsequence():
    # Longest decreasing subsequence of [4,1,5,3,7,6,2] has length 3 (e.g. 5,3,2).
    arr = [4, 1, 5, 3, 7, 6, 2]
    negated = [-v for v in arr]
    assert lis(negated) == 3


def test_tuple_input_supported():
    assert lis((3, 1, 2)) == 2


def test_tuple_input_matches_list_input():
    arr = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
    assert lis(tuple(arr)) == lis(list(arr)) == 6


def test_input_not_mutated():
    arr = [4, 1, 5, 3, 7, 6, 2]
    original = list(arr)
    lis(arr)
    assert arr == original


def test_repeated_call_is_deterministic():
    arr = [10, 9, 2, 5, 3, 7, 101, 18]
    results = {lis(arr) for _ in range(5)}
    assert results == {4}


# ---------------------------------------------------------------------------
# Repeated values (outside the stated precondition, but the implementation
# computes the strictly increasing LIS, so equal values must not extend a chain
# and must exercise the "value equals current tail" path)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([2, 2], 1),
        ([1, 1], 1),
        ([1, 1, 1, 1], 1),
        ([1, 3, 3], 2),
        ([1, 2, 2], 2),
        ([2, 2, 3], 2),
        ([1, 2, 1, 2], 2),
        ([3, 1, 3, 2, 3], 3),
        ([5, 5, 5, 6, 5, 6, 7], 3),
        ([1, 3, 3, 2, 2, 4], 3),
        ([2, 2, 2, 1], 1),
    ],
)
def test_repeated_values_use_strict_increase(arr, expected):
    assert lis(arr) == expected
    assert _reference_lis(arr) == expected


def test_equal_value_matching_current_tail_is_skipped():
    # The second 3 equals the tail of the length-2 chain and must not replace it.
    assert lis([1, 3, 3]) == 2


def test_equal_value_matching_length_one_tail_is_skipped():
    assert lis([2, 2]) == 1


@pytest.mark.parametrize("length", [1, 2, 3, 4, 5])
def test_all_equal_values_return_one(length):
    assert lis([7] * length) == 1


def test_exhaustive_small_alphabet_with_repeats_matches_reference():
    # All sequences of length 5 over a 3-symbol alphabet (243 cases).
    for seq in itertools.product(range(3), repeat=5):
        seq = list(seq)
        assert lis(seq) == _reference_lis(seq), f"mismatch on {seq}"


def test_random_repeated_values_match_reference_fixed_seed():
    rng = random.Random(606)
    for _ in range(200):
        n = rng.randint(0, 30)
        arr = [rng.randint(-5, 5) for _ in range(n)]
        assert lis(arr) == _reference_lis(arr), f"mismatch on {arr}"


# ---------------------------------------------------------------------------
# Exhaustive checks against the oracle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 6, 7])
def test_all_permutations_match_reference(n):
    for perm in itertools.permutations(range(n)):
        seq = list(perm)
        assert lis(seq) == _reference_lis(seq), f"mismatch on {seq}"


def test_permutation_of_five_length_distribution_matches_oracle():
    counts = {}
    oracle_counts = {}
    for perm in itertools.permutations(range(5)):
        seq = list(perm)
        k = lis(seq)
        counts[k] = counts.get(k, 0) + 1
        r = _reference_lis(seq)
        oracle_counts[r] = oracle_counts.get(r, 0) + 1
    assert sum(counts.values()) == 120
    assert counts == oracle_counts


# ---------------------------------------------------------------------------
# Randomized checks with fixed seed
# ---------------------------------------------------------------------------

def test_random_arrays_match_reference_fixed_seed():
    rng = random.Random(12345)
    for _ in range(300):
        n = rng.randint(0, 40)
        arr = rng.sample(range(-1000, 1000), n)
        assert lis(arr) == _reference_lis(arr), f"mismatch on {arr}"


def test_random_small_value_range_matches_reference_fixed_seed():
    rng = random.Random(987)
    for _ in range(200):
        n = rng.randint(1, 25)
        arr = rng.sample(range(0, 30), n)
        assert lis(arr) == _reference_lis(arr), f"mismatch on {arr}"


# ---------------------------------------------------------------------------
# Metamorphic properties
# ---------------------------------------------------------------------------

def test_appending_new_maximum_increases_by_exactly_one():
    rng = random.Random(2024)
    for _ in range(50):
        arr = rng.sample(range(-100, 100), rng.randint(0, 20))
        biggest = max(arr) + 1 if arr else 0
        assert lis(arr + [biggest]) == lis(arr) + 1


def test_prepending_new_minimum_increases_by_exactly_one():
    rng = random.Random(4048)
    for _ in range(50):
        arr = rng.sample(range(-100, 100), rng.randint(0, 20))
        smallest = min(arr) - 1 if arr else 0
        assert lis([smallest] + arr) == lis(arr) + 1


def test_prefix_lis_is_nondecreasing_and_steps_by_at_most_one():
    rng = random.Random(77)
    arr = rng.sample(range(-500, 500), 60)
    prev = 0
    for k in range(len(arr) + 1):
        cur = lis(arr[:k])
        assert cur >= prev
        assert cur - prev <= 1
        prev = cur


def test_lis_bounded_by_length():
    rng = random.Random(31337)
    for _ in range(50):
        arr = rng.sample(range(-100, 100), rng.randint(0, 30))
        assert 0 <= lis(arr) <= len(arr)


def test_adding_element_never_decreases_result():
    rng = random.Random(5)
    arr = rng.sample(range(-50, 50), 25)
    base = lis(arr)
    for extra in range(-60, 60, 7):
        if extra in arr:
            continue
        assert lis(arr + [extra]) >= base


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        lis(None)


@pytest.mark.parametrize("bad", [5, 3.14, True])
def test_non_iterable_scalar_raises_type_error(bad):
    with pytest.raises(TypeError):
        lis(bad)
