import bisect
import itertools
import random

import pytest

from find_in_sorted import find_in_sorted


# --- Helpers ----------------------------------------------------------------

def _valid_result(arr, x, result):
    """Spec oracle: result must be -1 iff x is absent, otherwise an index holding x."""
    lo = bisect.bisect_left(arr, x)
    hi = bisect.bisect_right(arr, x)
    if lo == hi:
        return result == -1
    return type(result) is int and lo <= result < hi


# --- Spec example -----------------------------------------------------------

def test_spec_example_returns_index_in_run_of_fives():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) in {2, 3, 4, 5}


def test_spec_example_absent_values_return_minus_one():
    arr = [3, 4, 5, 5, 5, 5, 6]
    assert find_in_sorted(arr, 2) == -1
    assert find_in_sorted(arr, 7) == -1


# --- Empty input ------------------------------------------------------------

@pytest.mark.parametrize("x", [0, 1, -1, 10**9])
def test_empty_list_returns_minus_one(x):
    assert find_in_sorted([], x) == -1


# --- Single element ---------------------------------------------------------

def test_single_element_found_returns_zero():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, 0, -7])
def test_single_element_absent_returns_minus_one(x):
    assert find_in_sorted([7], x) == -1


# --- Two elements -----------------------------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2], 1, 0),
        ([1, 2], 2, 1),
        ([1, 2], 0, -1),
        ([1, 2], 3, -1),
        ([1, 2], 2, 1),
    ],
    ids=["first", "second", "below", "above", "second-again"],
)
def test_two_elements(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


# --- Small distinct lists with exact expected indices -----------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 3, 5, 7, 9], 1, 0),
        ([1, 3, 5, 7, 9], 3, 1),
        ([1, 3, 5, 7, 9], 5, 2),
        ([1, 3, 5, 7, 9], 7, 3),
        ([1, 3, 5, 7, 9], 9, 4),
        ([1, 3, 5, 7, 9], 0, -1),
        ([1, 3, 5, 7, 9], 2, -1),
        ([1, 3, 5, 7, 9], 4, -1),
        ([1, 3, 5, 7, 9], 6, -1),
        ([1, 3, 5, 7, 9], 8, -1),
        ([1, 3, 5, 7, 9], 10, -1),
        ([2, 4, 6, 8, 10, 12], 2, 0),
        ([2, 4, 6, 8, 10, 12], 10, 4),
        ([2, 4, 6, 8, 10, 12], 12, 5),
        ([2, 4, 6, 8, 10, 12], 7, -1),
    ],
)
def test_small_distinct_lists_exact_index(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


# --- Negative numbers and zero ----------------------------------------------

@pytest.mark.parametrize(
    "x, expected",
    [
        (-10, 0),
        (-3, 1),
        (0, 2),
        (4, 3),
        (9, 4),
        (-11, -1),
        (-4, -1),
        (1, -1),
        (10, -1),
    ],
)
def test_negative_and_zero_values(x, expected):
    assert find_in_sorted([-10, -3, 0, 4, 9], x) == expected


def test_all_negative_list():
    arr = [-50, -40, -30, -20, -10]
    assert find_in_sorted(arr, -50) == 0
    assert find_in_sorted(arr, -30) == 2
    assert find_in_sorted(arr, -10) == 4
    assert find_in_sorted(arr, -35) == -1
    assert find_in_sorted(arr, 0) == -1


# --- Boundary values on a large distinct list -------------------------------

def test_first_and_last_element_of_large_list():
    arr = list(range(1000))
    assert find_in_sorted(arr, 0) == 0
    assert find_in_sorted(arr, 1) == 1
    assert find_in_sorted(arr, 998) == 998
    assert find_in_sorted(arr, 999) == 999


def test_values_just_outside_bounds_of_large_list():
    arr = list(range(1000))
    assert find_in_sorted(arr, -1) == -1
    assert find_in_sorted(arr, 1000) == -1
    assert find_in_sorted(arr, 10**9) == -1
    assert find_in_sorted(arr, -10**9) == -1


def test_large_integer_values():
    big = 10**18
    arr = [big, big + 1]
    assert find_in_sorted(arr, big) == 0
    assert find_in_sorted(arr, big + 1) == 1
    assert find_in_sorted(arr, big + 2) == -1
    assert find_in_sorted(arr, big - 1) == -1


# --- Every index of distinct lists of many sizes ----------------------------

@pytest.mark.parametrize("n", range(1, 31))
def test_every_index_found_in_distinct_list(n):
    arr = [3 * k + 1 for k in range(n)]
    for i, v in enumerate(arr):
        assert find_in_sorted(arr, v) == i, f"n={n}, i={i}"
        assert find_in_sorted(arr, v + 1) == -1, f"n={n}, gap after i={i}"
    assert find_in_sorted(arr, arr[0] - 1) == -1
    assert find_in_sorted(arr, arr[-1] + 1) == -1


# --- Exhaustive check over many small sizes ---------------------------------

@pytest.mark.parametrize("n", range(0, 11))
def test_exhaustive_small_sizes_distinct_values(n):
    # arr = [0, 2, 4, ..., 2n-2]; present values are even numbers in range.
    arr = list(range(0, 2 * n, 2))
    for x in range(-1, 2 * n + 1):
        if x % 2 == 0 and 0 <= x < 2 * n:
            expected = x // 2
        else:
            expected = -1
        assert find_in_sorted(arr, x) == expected, (
            f"n={n}, x={x}, arr={arr}"
        )


# --- Exhaustive over all sorted multisets with duplicates -------------------

@pytest.mark.parametrize("n", range(0, 7))
def test_exhaustive_all_sorted_multisets_over_three_values(n):
    for combo in itertools.combinations_with_replacement(range(3), n):
        arr = list(combo)
        for x in range(-1, 4):
            result = find_in_sorted(arr, x)
            assert _valid_result(arr, x, result), (
                f"arr={arr}, x={x}, result={result}"
            )


# --- Duplicates -------------------------------------------------------------

def test_duplicate_value_returns_valid_matching_index():
    arr = [3, 4, 5, 5, 5, 5, 6]
    i = find_in_sorted(arr, 5)
    assert i != -1
    assert 0 <= i < len(arr)
    assert arr[i] == 5


@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 1, 1, 1], 1),
        ([1, 2, 2, 2, 3], 2),
        ([1, 1, 2, 2, 3, 3], 1),
        ([1, 1, 2, 2, 3, 3], 3),
        ([0, 0, 0, 5, 5, 9, 9, 9, 9], 0),
        ([0, 0, 0, 5, 5, 9, 9, 9, 9], 9),
        ([-4, -4, -1, -1, -1, 2], -1),
        ([5, 5, 5], 5),
    ],
)
def test_duplicates_return_an_index_holding_x(arr, x):
    i = find_in_sorted(arr, x)
    assert i != -1
    assert 0 <= i < len(arr)
    assert arr[i] == x


@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 1, 1, 1], 0),
        ([1, 1, 1, 1], 2),
        ([1, 2, 2, 2, 3], 0),
        ([1, 2, 2, 2, 3], 4),
        ([1, 1, 3, 3], 2),
        ([1, 1, 2, 2, 3, 3], 0),
        ([1, 1, 2, 2, 3, 3], 4),
        ([5, 5, 5], 4),
        ([5, 5, 5], 6),
    ],
)
def test_duplicates_absent_value_returns_minus_one(arr, x):
    assert find_in_sorted(arr, x) == -1


@pytest.mark.parametrize("length", range(1, 16))
def test_all_equal_lists_of_many_lengths(length):
    arr = [4] * length
    i = find_in_sorted(arr, 4)
    assert 0 <= i < length
    assert arr[i] == 4
    assert find_in_sorted(arr, 3) == -1
    assert find_in_sorted(arr, 5) == -1


def test_all_equal_list_of_length_ten():
    arr = [4] * 10
    i = find_in_sorted(arr, 4)
    assert 0 <= i < 10
    assert arr[i] == 4
    assert find_in_sorted(arr, 3) == -1
    assert find_in_sorted(arr, 5) == -1


# --- Seeded random oracle tests ---------------------------------------------

def test_random_small_lists_with_duplicates_match_oracle():
    rng = random.Random(20240601)
    for _ in range(300):
        size = rng.randint(0, 40)
        arr = sorted(rng.randint(-5, 5) for _ in range(size))
        for x in range(-7, 8):
            result = find_in_sorted(arr, x)
            assert _valid_result(arr, x, result), (
                f"arr={arr}, x={x}, result={result}"
            )


def test_random_large_list_matches_oracle():
    rng = random.Random(777)
    arr = sorted(rng.randint(0, 50000) for _ in range(100000))
    queries = [rng.randint(-10, 50010) for _ in range(500)]
    queries += [arr[rng.randrange(len(arr))] for _ in range(500)]
    for x in queries:
        result = find_in_sorted(arr, x)
        assert _valid_result(arr, x, result), f"x={x}, result={result}"


# --- Input preservation and types -------------------------------------------

def test_input_list_is_not_mutated():
    arr = [1, 3, 5, 7, 9, 11]
    snapshot = list(arr)
    find_in_sorted(arr, 7)
    find_in_sorted(arr, 4)
    assert arr == snapshot


def test_input_with_duplicates_is_not_mutated():
    arr = [1, 2, 2, 2, 3]
    snapshot = list(arr)
    find_in_sorted(arr, 2)
    find_in_sorted(arr, 5)
    assert arr == snapshot


def test_returns_int_type():
    arr = [10, 20, 30]
    assert type(find_in_sorted(arr, 20)) is int
    assert type(find_in_sorted(arr, 25)) is int


def test_result_is_always_minus_one_or_valid_index():
    arr = [2, 4, 4, 6, 8]
    for x in range(-2, 12):
        r = find_in_sorted(arr, x)
        assert r == -1 or 0 <= r < len(arr)


# --- Error conditions -------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


def test_non_sequence_input_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(5, 1)


def test_none_query_on_nonempty_list_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted([1, 2, 3], None)


# --- Performance sanity on a large input ------------------------------------

def test_large_list_sampled_lookups():
    n = 200000
    arr = list(range(0, 2 * n, 2))  # evens only
    for x in range(0, 2 * n, 997):
        if x % 2 == 0:
            assert find_in_sorted(arr, x) == x // 2
        else:
            assert find_in_sorted(arr, x) == -1
    assert find_in_sorted(arr, 2 * n - 2) == n - 1
    assert find_in_sorted(arr, 2 * n) == -1
    assert find_in_sorted(arr, -2) == -1
