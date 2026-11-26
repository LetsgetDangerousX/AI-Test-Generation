import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    """Reference oracle: max over all contiguous sublists, including the empty one."""
    n = len(arr)
    return max(sum(arr[i:j]) for i in range(n + 1) for j in range(i, n + 1))


# --- Spec example -----------------------------------------------------------

def test_spec_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


# --- Empty and trivial inputs ----------------------------------------------

def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


def test_single_positive_element():
    assert max_sublist_sum([5]) == 5


def test_single_zero_element():
    assert max_sublist_sum([0]) == 0


def test_single_negative_element_returns_zero():
    # Empty sublist is allowed, so the result is 0, not -1.
    assert max_sublist_sum([-1]) == 0


def test_single_large_negative_returns_zero():
    assert max_sublist_sum([-10**9]) == 0


# --- All-positive / all-nonpositive ----------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3], 6),
        ([1, 1, 1, 1, 1], 5),
        ([7, 0, 7], 14),
        ([100, 200, 300], 600),
    ],
)
def test_all_nonnegative(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr",
    [
        [-1, -2, -3],
        [-5, -2, -9],
        [0, 0, 0],
        [-1, 0, -1],
        [-100, -1, -50],
    ],
)
def test_all_nonpositive_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


# --- Mixed-sign cases with known answers -----------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),   # Kadane classic
        ([-2, -3, 4, -1, -2, 1, 5, -3], 7),     # 4 - 1 - 2 + 1 + 5
        ([1, -1, 1, -1], 1),
        ([-1, 5, -1], 5),
        ([0, -1, 0, 2, 0], 2),
        ([3, -10, 5], 5),
        ([5, -10, 3], 5),
        ([-10, 3, 4, -10], 7),
        ([3, 4, -10, 5], 7),
        ([1, -2, 3, -4, 5, -6, 7], 7),
        ([2, -1, 2, -1, 2], 4),
    ],
)
def test_mixed_sign_known_values(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_best_sublist_in_middle():
    assert max_sublist_sum([-9, 2, 3, -100, -7]) == 5


def test_best_sublist_is_entire_list():
    assert max_sublist_sum([4, -1, 2, 1]) == 6


def test_best_sublist_is_single_element_among_negatives():
    assert max_sublist_sum([-4, -2, 9, -8, -1]) == 9


def test_zero_does_not_extend_or_break_run():
    assert max_sublist_sum([2, 0, 0, 3]) == 5


def test_negative_gap_not_worth_crossing():
    # Crossing -4 would give 3 + -4 + 5 = 4, less than 5 alone.
    assert max_sublist_sum([3, -4, 5]) == 5


def test_negative_gap_worth_crossing():
    # Crossing -1 gives 3 - 1 + 5 = 7, better than either side alone.
    assert max_sublist_sum([3, -1, 5]) == 7


# --- Boundary and magnitude ------------------------------------------------

def test_large_values_do_not_overflow():
    assert max_sublist_sum([10**18, -1, 10**18]) == 2 * 10**18 - 1


def test_large_negative_between_positives_is_not_crossed():
    assert max_sublist_sum([10**12, -10**13, 10**12]) == 10**12


def test_result_is_int_type():
    result = max_sublist_sum([1, 2, -1, 3])
    assert isinstance(result, int)
    assert result == 5


def test_returns_zero_not_none_for_empty():
    assert max_sublist_sum([]) is not None
    assert max_sublist_sum([]) == 0


# --- Input handling --------------------------------------------------------

def test_does_not_mutate_input():
    arr = [4, -5, 2, 1, -1, 3]
    snapshot = list(arr)
    max_sublist_sum(arr)
    assert arr == snapshot


def test_tuple_input_is_accepted():
    assert max_sublist_sum((4, -5, 2, 1, -1, 3)) == 5


def test_repeated_calls_are_independent():
    assert max_sublist_sum([1, -5, 2]) == 2
    assert max_sublist_sum([-1, -2]) == 0
    assert max_sublist_sum([3, 3]) == 6


# --- Error conditions ------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(None)


def test_non_iterable_int_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(5)


def test_string_element_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum([1, "2", 3])


def test_none_element_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum([1, None, 2])


# --- Property-style checks against brute force (fixed seed) -----------------

def test_matches_brute_force_on_random_small_lists():
    rng = random.Random(2024)
    for _ in range(300):
        n = rng.randint(0, 12)
        arr = [rng.randint(-10, 10) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


def test_matches_brute_force_on_random_all_negative_lists():
    rng = random.Random(77)
    for _ in range(100):
        n = rng.randint(0, 8)
        arr = [rng.randint(-20, -1) for _ in range(n)]
        assert max_sublist_sum(arr) == 0 == brute_force(arr), arr


def test_matches_brute_force_on_random_all_positive_lists():
    rng = random.Random(99)
    for _ in range(100):
        n = rng.randint(0, 8)
        arr = [rng.randint(0, 20) for _ in range(n)]
        assert max_sublist_sum(arr) == sum(arr) == brute_force(arr), arr
