import itertools
import random

import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    """Reference implementation: max over all contiguous slices, including empty."""
    n = len(arr)
    return max(sum(arr[i:j]) for i in range(n + 1) for j in range(i, n + 1))


# --- Spec example -----------------------------------------------------------

def test_spec_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


# --- Empty and single-element inputs ----------------------------------------

def test_empty_list_returns_zero():
    assert max_sublist_sum([]) == 0


@pytest.mark.parametrize("value", [1, 7, 1000000])
def test_single_positive_element(value):
    assert max_sublist_sum([value]) == value


@pytest.mark.parametrize("value", [-1, -7, -1000000])
def test_single_negative_element_returns_zero(value):
    # The empty sublist (sum 0) is allowed, so a lone negative gives 0.
    assert max_sublist_sum([value]) == 0


def test_single_zero():
    assert max_sublist_sum([0]) == 0


# --- Uniform inputs ----------------------------------------------------------

def test_all_positive_returns_total_sum():
    assert max_sublist_sum([1, 2, 3, 4, 5]) == 15


def test_all_negative_returns_zero():
    assert max_sublist_sum([-3, -1, -4, -1, -5]) == 0


def test_all_zeros_returns_zero():
    assert max_sublist_sum([0, 0, 0, 0]) == 0


def test_mixed_zeros_and_negatives_returns_zero():
    assert max_sublist_sum([0, -2, 0, -1, 0]) == 0


# --- Known mixed cases -------------------------------------------------------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),   # classic Kadane example, [4,-1,2,1]
        ([1, 2, 3, -10, 5], 6),                 # prefix 1+2+3 beats the trailing element
        ([1, 2, 3, -10, 5, 4], 9),              # suffix [5,4]=9 beats prefix 6 and full sum 5
        ([-1, 5, -1], 5),                       # negative on both sides excluded
        ([3, 0, -1, 0, 3], 5),                  # zeros do not break the run
        ([-100, 50], 50),                       # best is the later positive alone
        ([50, -100], 50),                       # best is the earlier positive alone
        ([-5, 10, -3, 2], 10),                  # 10 + (-3) + 2 = 9 < 10
        ([-5, 10, -3, 4], 11),                  # 10 + (-3) + 4 = 11
        ([2, -1, 2, -1, 2], 4),                 # whole list: 2-1+2-1+2 = 4
        ([-1, -2, 7, -3, -4], 7),               # single peak in the middle
        ([-1, -1, -1, -1, 1, 9], 10),           # suffix [1,9] = 10
    ],
)
def test_known_cases(arr, expected):
    assert max_sublist_sum(arr) == expected


# --- Position of the maximum sublist ----------------------------------------

def test_maximum_at_start():
    assert max_sublist_sum([9, -1, -1, -1, -1, 1]) == 9


def test_maximum_at_end():
    assert max_sublist_sum([-1, -1, -1, -1, 1, 9]) == 10


def test_maximum_in_middle():
    assert max_sublist_sum([-4, -4, 6, -1, 3, -4, -4]) == 8


def test_maximum_spans_entire_list_with_negative_prefix_dropped():
    # Best sublist is [4, -1, 2, 1]; the leading -2 must be dropped.
    assert max_sublist_sum([-2, 4, -1, 2, 1]) == 6


# --- Boundary and magnitude --------------------------------------------------

def test_large_values_do_not_overflow():
    big = 10 ** 18
    assert max_sublist_sum([big, big]) == 2 * big


def test_large_negative_values_are_discarded():
    assert max_sublist_sum([-(10 ** 18), 5, -(10 ** 18), 3]) == 5


def test_two_element_positive_and_negative_boundaries():
    assert max_sublist_sum([1, -1]) == 1
    assert max_sublist_sum([-1, 1]) == 1


def test_result_is_not_negative_for_any_input():
    assert max_sublist_sum([-9, -8, -7]) >= 0


# --- Input handling ----------------------------------------------------------

def test_input_list_is_not_mutated():
    arr = [4, -5, 2, 1, -1, 3]
    snapshot = list(arr)
    max_sublist_sum(arr)
    assert arr == snapshot


def test_returns_int_for_int_input():
    result = max_sublist_sum([1, -2, 3])
    assert isinstance(result, int)
    assert result == 3


def test_tuple_input_matches_list_input():
    arr = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    assert max_sublist_sum(tuple(arr)) == max_sublist_sum(arr) == 6


def test_repeated_calls_are_independent():
    assert max_sublist_sum([5, -10, 5]) == 5
    assert max_sublist_sum([]) == 0
    assert max_sublist_sum([5, -10, 5]) == 5


# --- Error conditions --------------------------------------------------------

@pytest.mark.parametrize("bad", [None, 5, 3.5])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        max_sublist_sum(bad)


def test_non_numeric_elements_raise_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(["a", "b"])


def test_none_element_raises_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum([1, None, 2])


# --- Property-style comparison against brute force (fixed seed) --------------

def test_matches_brute_force_on_random_small_lists():
    rng = random.Random(20240601)
    for _ in range(300):
        n = rng.randint(0, 12)
        arr = [rng.randint(-10, 10) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


def test_matches_brute_force_on_random_wide_range_lists():
    rng = random.Random(777)
    for _ in range(200):
        n = rng.randint(1, 10)
        arr = [rng.randint(-1000, 1000) for _ in range(n)]
        assert max_sublist_sum(arr) == brute_force(arr), arr


def test_matches_brute_force_on_all_small_patterns():
    # Exhaustive check over every list of length 1..4 with values in {-2,-1,0,1,2}.
    values = [-2, -1, 0, 1, 2]
    for n in range(1, 5):
        for arr in itertools.product(values, repeat=n):
            arr = list(arr)
            assert max_sublist_sum(arr) == brute_force(arr), arr
