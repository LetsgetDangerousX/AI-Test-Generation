import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    """Reference implementation: max over all contiguous slices, including empty."""
    best = 0
    n = len(arr)
    for i in range(n + 1):
        for j in range(i, n + 1):
            best = max(best, sum(arr[i:j]))
    return best


# ---------- Spec example ----------

def test_spec_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


# ---------- Normal cases ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
        ([1, 2, 3], 6),
        ([1, -1, 1, -1, 1], 1),
        ([-1, 5, -1], 5),
        ([3, -1, -1, -1, 10], 10),
        ([-3, 7, -2, 5, -8, 3], 10),
        ([2, 0, -1, 0, 3], 4),
        ([1, 2, -100, 3, 4], 7),
        ([5, -10, 3, 4], 7),
        ([5, -10, 5], 5),
        ([5, -5, 5], 5),
        ([-10, 3, 4], 7),
    ],
    ids=[
        "classic_kadane",
        "all_positive",
        "alternating_unit",
        "peak_in_middle",
        "large_tail_wins",
        "mixed_middle_run",
        "zeros_interleaved",
        "big_negative_resets",
        "reset_needed_not_just_max",
        "single_dip_between_fives",
        "whole_array_ties",
        "negative_prefix_reset",
    ],
)
def test_normal_cases(arr, expected):
    assert max_sublist_sum(arr) == expected


# ---------- Edge cases ----------

def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


def test_single_zero():
    assert max_sublist_sum([0]) == 0


def test_single_positive():
    assert max_sublist_sum([5]) == 5


def test_single_negative_returns_zero():
    # Empty sublist (sum 0) is allowed by the spec definition.
    assert max_sublist_sum([-5]) == 0


@pytest.mark.parametrize(
    "arr",
    [
        [-1, -2, -3],
        [-100, -1],
        [-7, -7, -7, -7],
    ],
    ids=["three_negatives", "two_negatives", "all_equal_negatives"],
)
def test_all_negative_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


def test_all_zeros():
    assert max_sublist_sum([0, 0, 0]) == 0


def test_single_negative_at_start_does_not_seed_result():
    # A faulty version seeding max_so_far with arr[0] would return -1 here.
    assert max_sublist_sum([-1, -2]) == 0


def test_tuple_input_is_accepted():
    assert max_sublist_sum((1, 2, -5, 4)) == 4


def test_generator_input_is_accepted():
    assert max_sublist_sum(iter([1, 2, 3])) == 6


def test_input_list_not_mutated():
    arr = [1, -2, 3, -4, 5]
    copy = list(arr)
    max_sublist_sum(arr)
    assert arr == copy


def test_result_is_int_for_int_input():
    result = max_sublist_sum([1, -2, 3])
    assert isinstance(result, int)
    assert result == 3


# ---------- Boundary values ----------

def test_large_values_no_overflow_semantics():
    assert max_sublist_sum([10**12, -1, 10**12]) == 2 * 10**12 - 1


def test_large_negative_values():
    assert max_sublist_sum([-(10**12), 3, -(10**12)]) == 3


def test_running_sum_drops_then_recovers():
    # Running sum goes negative, must restart from zero.
    assert max_sublist_sum([-5, -5, 1, 1, 1]) == 3


def test_exact_zero_crossing_keeps_running_total():
    # Running total returns to exactly 0 then continues; 0 should not discard a positive run.
    assert max_sublist_sum([3, -3, 4]) == 4


def test_best_run_is_prefix():
    assert max_sublist_sum([9, -1, -1, -1, -1, -1]) == 9


def test_best_run_is_suffix():
    assert max_sublist_sum([-1, -1, -1, -1, -1, 9]) == 9


# ---------- Error conditions ----------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(None)


def test_non_iterable_int_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(5)


def test_string_elements_raise_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum("abc")


# ---------- Property-style check against brute force (fixed seed) ----------

def test_matches_brute_force_on_seeded_random_lists():
    rng = random.Random(12345)
    for _ in range(200):
        n = rng.randint(0, 12)
        arr = [rng.randint(-20, 20) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


def test_matches_brute_force_on_seeded_all_negative_lists():
    rng = random.Random(777)
    for _ in range(100):
        n = rng.randint(1, 10)
        arr = [rng.randint(-50, -1) for _ in range(n)]
        assert max_sublist_sum(arr) == 0 == brute_force(arr), arr
