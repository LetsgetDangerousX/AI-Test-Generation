import itertools
import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    """Reference oracle: max over all contiguous slices, including the empty slice."""
    n = len(arr)
    return max(sum(arr[i:j]) for i in range(n + 1) for j in range(i, n + 1))


# ---------- Spec example ----------

def test_spec_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


# ---------- Empty and single-element inputs ----------

def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


@pytest.mark.parametrize("value, expected", [
    (0, 0),
    (1, 1),
    (-1, 0),
    (7, 7),
    (-7, 0),
    (10**18, 10**18),
    (-(10**18), 0),
])
def test_single_element(value, expected):
    assert max_sublist_sum([value]) == expected


# ---------- Basic normal cases ----------

@pytest.mark.parametrize("arr, expected", [
    ([1, 2, 3], 6),
    ([2, -1, 2], 3),
    ([3, -1, -1, 3], 4),
    ([5, -9, 6], 6),
    ([-1, 5, -1], 5),
    ([1, -1, 1, -1, 1], 1),
    ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
    ([-1, -2, 3, -1], 3),
    ([-9, 6, -1, 5], 10),
    ([-5, -4, 1, 2, 3], 6),
    ([1, 2, 3, -100, -50], 6),
    ([0, -1, 0, 2, 0], 2),
], ids=[
    "all_positive",
    "single_negative_between",
    "two_negatives_between",
    "big_drop_then_rise",
    "lone_positive_between_negatives",
    "alternating_ones",
    "classic_kadane",
    "negatives_then_block",
    "block_with_internal_dip",
    "block_at_end",
    "block_at_start",
    "zeros_around_block",
])
def test_normal_cases(arr, expected):
    assert max_sublist_sum(arr) == expected


# ---------- All non-positive inputs return zero (empty sublist) ----------

@pytest.mark.parametrize("arr", [
    [-1],
    [-3, -1, -2],
    [0, 0, 0],
    [-4, 0, -2],
    [-10, -20, -30, -40],
], ids=["one_neg", "all_neg", "all_zero", "neg_zero_neg", "long_neg"])
def test_no_positive_sum_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


# ---------- Boundary and special values ----------

def test_zeros_do_not_change_result():
    assert max_sublist_sum([0, 0, 4, 0, 0]) == 4


def test_zero_separating_blocks():
    assert max_sublist_sum([3, 0, -1, 0, 2]) == 4


def test_large_values_no_overflow_semantics():
    assert max_sublist_sum([10**12, -10**12, 10**12]) == 10**12


def test_large_values_whole_array_best():
    # Whole array sums to 2*10**15 - 1, but the best slice is [10**15, 10**15]
    # (dropping the trailing -1) which sums to 2*10**15.
    assert max_sublist_sum([10**15, 10**15, -1]) == 2 * 10**15


def test_large_values_trailing_positive_included():
    # Whole array is the best slice here: 2*10**15 + 1.
    assert max_sublist_sum([10**15, 10**15, 1]) == 2 * 10**15 + 1


def test_returns_int_type():
    result = max_sublist_sum([1, -2, 3])
    assert isinstance(result, int)
    assert result == 3


def test_negative_prefix_then_full_positive_suffix():
    assert max_sublist_sum([-100, 1, 2, 3, 4]) == 10


def test_max_element_not_selected_when_neighbors_cancel():
    # Best slice is the single 5, not extended across the -3 and 2.
    assert max_sublist_sum([5, -3, 2]) == 5


def test_running_sum_reset_after_deep_negative():
    # Must restart after the -10; a faulty implementation that never resets
    # would return 4 + ... incorrectly.
    assert max_sublist_sum([4, -10, 3, 1]) == 4


def test_best_block_after_long_negative_run():
    assert max_sublist_sum([-1, -1, -1, 2, 2, -1, -1]) == 4


# ---------- Input handling ----------

def test_does_not_mutate_input():
    arr = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    snapshot = list(arr)
    max_sublist_sum(arr)
    assert arr == snapshot


def test_accepts_tuple():
    assert max_sublist_sum((4, -5, 2, 1, -1, 3)) == 5


def test_accepts_generator():
    gen = (x for x in [4, -5, 2, 1, -1, 3])
    assert max_sublist_sum(gen) == 5


def test_repeated_calls_are_independent():
    arr = [1, -2, 3]
    assert max_sublist_sum(arr) == 3
    assert max_sublist_sum(arr) == 3
    assert max_sublist_sum([-1]) == 0
    assert max_sublist_sum(arr) == 3


# ---------- Error conditions ----------

def test_none_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(None)


def test_integer_scalar_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(5)


def test_string_input_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum("abc")


# ---------- Exhaustive comparison against brute force ----------

def test_exhaustive_small_lists_match_brute_force():
    values = [-2, -1, 0, 1, 2]
    for length in range(0, 5):
        for combo in itertools.product(values, repeat=length):
            arr = list(combo)
            assert max_sublist_sum(arr) == brute_force(arr), arr


def test_random_lists_match_brute_force_fixed_seed():
    rng = random.Random(12345)
    for _ in range(200):
        n = rng.randint(0, 12)
        arr = [rng.randint(-20, 20) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


# ---------- Large inputs (linear-time check) ----------

def test_large_all_positive():
    assert max_sublist_sum([1] * 200000) == 200000


def test_large_all_negative():
    assert max_sublist_sum([-1] * 200000) == 0


def test_large_alternating():
    assert max_sublist_sum([1, -1] * 100000) == 1


def test_large_block_in_middle():
    arr = [-1] * 50000 + [1] * 100000 + [-1] * 50000
    assert max_sublist_sum(arr) == 100000
