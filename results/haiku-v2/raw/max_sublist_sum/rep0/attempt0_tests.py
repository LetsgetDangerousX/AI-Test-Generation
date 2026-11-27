import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    """Reference: max over all contiguous slices arr[i:j] with 0 <= i <= j <= len(arr)."""
    n = len(arr)
    return max(
        sum(arr[i:j])
        for i in range(n + 1)
        for j in range(i, n + 1)
    )


# --- Spec example and basic cases ---

def test_spec_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


def test_single_positive_element():
    assert max_sublist_sum([7]) == 7


def test_single_negative_element_returns_zero():
    # The empty sublist is allowed, so the result is never negative.
    assert max_sublist_sum([-3]) == 0


def test_single_zero_element():
    assert max_sublist_sum([0]) == 0


def test_all_positive():
    assert max_sublist_sum([1, 2, 3]) == 6


def test_all_negative_returns_zero():
    assert max_sublist_sum([-1, -2, -3]) == 0


def test_all_zeros():
    assert max_sublist_sum([0, 0, 0, 0]) == 0


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
        ([-2, -3, 4, -1, -2, 1, 5, -3], 7),
        ([1, -1, 1, -1, 1], 1),
        ([4, -1, -1, 4], 6),
        ([5, -6, 10], 10),
        ([3, -10, 4, 5], 9),
        ([5, -10, 1, 2, 3], 6),
        ([-100, 50, -1], 50),
        ([0, 0, 5, 0], 5),
        ([0, -1, 0, -2, 3], 3),
        ([-1, 0, -1], 0),
        ([2, -1], 2),
        ([-1, 2], 2),
    ],
    ids=[
        "classic_mixed",
        "kadane_textbook",
        "alternating_sign",
        "dip_does_not_reset_good_run",
        "peak_then_dip_then_bigger_peak",
        "max_at_end",
        "max_at_end_after_negative_block",
        "max_in_middle_negatives_around",
        "zeros_around_positive",
        "zeros_and_negatives_then_positive",
        "negative_zero_negative",
        "positive_then_negative",
        "negative_then_positive",
    ],
)
def test_parametrized_cases(arr, expected):
    assert max_sublist_sum(arr) == expected


# --- Boundary and size cases ---

def test_long_all_positive():
    assert max_sublist_sum([1] * 1000) == 1000


def test_long_all_negative():
    assert max_sublist_sum([-1] * 1000) == 0


def test_long_alternating_nets_one_cell():
    arr = [1, -1] * 500
    assert max_sublist_sum(arr) == 1


def test_whole_list_is_best():
    arr = [3, 1, 4, 1, 5, 9, 2, 6]
    assert max_sublist_sum(arr) == sum(arr) == 31


def test_best_is_single_element_in_long_list():
    arr = [-5] * 50 + [100] + [-5] * 50
    assert max_sublist_sum(arr) == 100


def test_best_block_in_middle_of_long_list():
    arr = [-1] * 20 + [2] * 10 + [-1] * 20
    assert max_sublist_sum(arr) == 20


def test_large_integers_no_overflow():
    big = 10**12
    assert max_sublist_sum([big, -1, big]) == 2 * big - 1


def test_single_large_negative_returns_zero():
    assert max_sublist_sum([-10**9]) == 0


def test_large_positive_below_sum_of_others():
    assert max_sublist_sum([10**9, -1, 1]) == 10**9


# --- Type behavior ---

def test_int_input_returns_int():
    result = max_sublist_sum([1, -2, 3])
    assert isinstance(result, int)
    assert result == 3


def test_float_input():
    assert max_sublist_sum([1.5, -0.5, 2.0]) == 3.0


def test_float_all_negative_returns_zero():
    assert max_sublist_sum([-0.25, -1.5]) == 0


def test_input_list_not_mutated():
    arr = [4, -5, 2, 1, -1, 3]
    snapshot = list(arr)
    max_sublist_sum(arr)
    assert arr == snapshot


def test_repeated_calls_are_independent():
    arr = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    first = max_sublist_sum(arr)
    second = max_sublist_sum(arr)
    assert first == second == 6


# --- Error conditions ---

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(None)


def test_non_iterable_int_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(5)


def test_string_elements_raise_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(["a", "b"])


def test_mixed_str_and_int_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum([1, "2", 3])


def test_none_element_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum([1, None, 2])


# --- Cross-check against brute force with fixed seed ---

def test_matches_brute_force_random_small_lists():
    rng = random.Random(12345)
    for _ in range(300):
        n = rng.randint(0, 12)
        arr = [rng.randint(-10, 10) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


def test_matches_brute_force_random_wider_range():
    rng = random.Random(777)
    for _ in range(200):
        n = rng.randint(0, 10)
        arr = [rng.randint(-1000, 1000) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


def test_matches_brute_force_mostly_negative():
    rng = random.Random(2024)
    for _ in range(200):
        n = rng.randint(1, 12)
        arr = [rng.randint(-20, 3) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr
