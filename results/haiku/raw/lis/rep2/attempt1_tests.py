import random

import pytest

from lis import lis


def _reference_lis(seq):
    """Quadratic dynamic-programming oracle used to check the implementation."""
    n = len(seq)
    if n == 0:
        return 0
    best = [1] * n
    for i in range(n):
        for j in range(i):
            if seq[j] < seq[i] and best[j] + 1 > best[i]:
                best[i] = best[j] + 1
    return max(best)


def _reference_lds(seq):
    """Longest strictly decreasing subsequence via negation."""
    return _reference_lis([-x for x in seq])


# ---------- Spec example and tiny inputs ----------

def test_spec_example_returns_three():
    assert lis([4, 1, 5, 3, 7, 6, 2]) == 3


def test_empty_sequence_returns_zero():
    assert lis([]) == 0


def test_single_element_returns_one():
    assert lis([42]) == 1


def test_single_negative_element_returns_one():
    assert lis([-7]) == 1


def test_single_zero_returns_one():
    assert lis([0]) == 1


def test_two_increasing_returns_two():
    assert lis([1, 2]) == 2


def test_two_decreasing_returns_one():
    assert lis([2, 1]) == 1


# ---------- Monotone sequences ----------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50, 200])
def test_strictly_increasing_range_returns_length(n):
    assert lis(list(range(n))) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 50, 200])
def test_strictly_decreasing_returns_one(n):
    assert lis(list(range(n, 0, -1))) == 1


def test_increasing_with_large_magnitudes():
    seq = [10**18 + k * 10**15 for k in range(20)]
    assert lis(seq) == 20


def test_increasing_negative_values():
    assert lis([-5, -4, -3, -2, -1]) == 5


def test_decreasing_negative_values_returns_one():
    assert lis([-1, -2, -3, -4]) == 1


# ---------- Known hand-checked cases ----------

@pytest.mark.parametrize(
    "seq, expected",
    [
        ([10, 9, 2, 5, 3, 7, 101, 18], 4),
        ([3, 10, 2, 1, 20], 3),
        ([50, 3, 10, 7, 40, 80], 4),
        ([1, 9, 2, 8, 3, 7, 4], 4),
        ([2, 5, 3, 7, 11, 8, 10, 13, 6], 6),
        ([-5, -3, -1, 0, 2], 5),
        ([1, 2, 3, 4, 0], 4),
        ([0, 4, 1, 3, 2], 3),
        ([5, 1, 2, 3, 4], 4),
        ([2, 1, 4, 3, 6, 5], 3),  # 2, 4, 6
    ],
)
def test_known_cases(seq, expected):
    assert lis(seq) == expected


# ---------- Order sensitivity ----------

def test_reversing_increasing_sequence_changes_answer():
    assert lis([1, 2, 3, 4, 5]) == 5
    assert lis([5, 4, 3, 2, 1]) == 1


def test_non_contiguous_subsequence_is_found():
    # Best subsequence 1,2,3,4 skips the interleaved values.
    assert lis([1, 100, 2, 200, 3, 300, 4]) == 4


def test_longest_run_at_end_is_found():
    assert lis([9, 8, 7, 1, 2, 3, 4, 5]) == 5


def test_longest_run_at_start_is_found():
    assert lis([1, 2, 3, 4, 5, 0, -1, -2]) == 5


def test_greedy_choice_must_not_discard_longer_chain():
    # Taking 1 then 2 early would give 2; 3,4,5,6 gives 4.
    assert lis([1, 2, 3, 4, 5, 6]) == 6
    assert lis([7, 3, 4, 5, 6]) == 4


# ---------- Boundary and bound properties ----------

@pytest.mark.parametrize("seq", [[3, 1, 2], [9, 8, 7, 6], [1, 5, 2, 4, 3], [0, -1, 1]])
def test_result_is_between_one_and_length_for_nonempty(seq):
    result = lis(seq)
    assert 1 <= result <= len(seq)


def test_result_equals_length_only_when_already_increasing():
    assert lis([1, 2, 3]) == 3
    assert lis([1, 3, 2]) == 2


def test_result_is_always_at_least_one_for_nonempty_input():
    assert lis([-100, 100]) == 2
    assert lis([100, -100]) == 1


# ---------- Repeated values (outside the uniqueness precondition) ----------
# The implementation counts strictly increasing subsequences, so equal values
# must not extend one another. These cases exercise the path where a value
# ties the tail of a shorter chain.

@pytest.mark.parametrize(
    "seq, expected",
    [
        ([2, 2], 1),
        ([5, 5, 5], 1),
        ([1, 5, 5], 2),
        ([1, 2, 2, 3], 3),
        ([1, 3, 3, 2, 4], 3),
    ],
)
def test_duplicate_values_count_strictly(seq, expected):
    assert lis(seq) == expected


@pytest.mark.parametrize("seed", range(10))
def test_matches_strict_reference_with_duplicates(seed):
    rng = random.Random(7000 + seed)
    seq = rng.choices(range(-10, 10), k=rng.randint(0, 30))
    assert lis(seq) == _reference_lis(seq)


# ---------- Input types ----------

def test_tuple_input_matches_list_input():
    seq = [4, 1, 5, 3, 7, 6, 2]
    assert lis(tuple(seq)) == lis(seq) == 3


def test_range_input_is_supported():
    assert lis(range(7)) == 7


def test_input_list_is_not_mutated():
    seq = [4, 1, 5, 3, 7, 6, 2]
    snapshot = list(seq)
    lis(seq)
    assert seq == snapshot


def test_repeated_calls_are_independent():
    seq = [3, 10, 2, 1, 20]
    first = lis(seq)
    second = lis(seq)
    assert first == second == 3


# ---------- Error conditions ----------

@pytest.mark.parametrize("bad", [None, 5, 3.14])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        lis(bad)


# ---------- Randomized checks against an oracle (fixed seeds) ----------

@pytest.mark.parametrize("seed", range(25))
def test_matches_reference_on_random_unique_sequences(seed):
    rng = random.Random(seed)
    n = rng.randint(0, 40)
    seq = rng.sample(range(-100, 100), n)
    assert lis(seq) == _reference_lis(seq)


@pytest.mark.parametrize("seed", range(15))
def test_matches_reference_on_random_permutations(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(1, 60)
    perm = rng.sample(range(n), n)
    assert lis(perm) == _reference_lis(perm)


@pytest.mark.parametrize("seed", range(10))
def test_reverse_gives_longest_decreasing(seed):
    rng = random.Random(2000 + seed)
    n = rng.randint(1, 40)
    seq = rng.sample(range(-50, 50), n)
    assert lis(list(reversed(seq))) == _reference_lds(seq)


# ---------- Invariance properties ----------

@pytest.mark.parametrize("seed", range(8))
def test_invariant_under_translation(seed):
    rng = random.Random(3000 + seed)
    seq = rng.sample(range(-30, 30), rng.randint(0, 25))
    shifted = [x + 12345 for x in seq]
    assert lis(shifted) == lis(seq)


@pytest.mark.parametrize("seed", range(8))
def test_invariant_under_positive_scaling(seed):
    rng = random.Random(4000 + seed)
    seq = rng.sample(range(-30, 30), rng.randint(0, 25))
    scaled = [x * 7 for x in seq]
    assert lis(scaled) == lis(seq)


@pytest.mark.parametrize("seed", range(8))
def test_negation_gives_longest_decreasing(seed):
    rng = random.Random(5000 + seed)
    seq = rng.sample(range(-30, 30), rng.randint(0, 25))
    negated = [-x for x in seq]
    assert lis(negated) == _reference_lds(seq)


@pytest.mark.parametrize("seed", range(5))
def test_appending_larger_value_increases_result_by_at_most_one(seed):
    rng = random.Random(6000 + seed)
    seq = rng.sample(range(-30, 30), rng.randint(0, 20))
    base = lis(seq)
    bigger = max(seq, default=0) + 1
    extended = lis(seq + [bigger])
    assert extended == base + 1


# ---------- Moderate size, bounded runtime ----------

def test_moderate_sorted_input_runs_quickly():
    seq = list(range(300))
    assert lis(seq) == 300


def test_moderate_reversed_input_runs_quickly():
    seq = list(range(300, 0, -1))
    assert lis(seq) == 1
