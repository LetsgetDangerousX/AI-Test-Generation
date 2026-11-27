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
    arr = list(range(1, 51)) + list(range(100, 50, -1))
    assert lis(arr) == 50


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


# ---------- Input type handling ----------

def test_tuple_input():
    assert lis((4, 1, 5, 3, 7, 6, 2)) == 3


def test_range_input():
    assert lis(range(7)) == 7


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
