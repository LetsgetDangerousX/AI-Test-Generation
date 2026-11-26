import pytest

from find_in_sorted import find_in_sorted


# --- Spec example -----------------------------------------------------------

def test_spec_example_returns_index_3():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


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
        ([1, 2], 1 + 1, 1),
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
        ([1, 2, 2, 2, 3], 1),
        ([1, 2, 2, 2, 3], 4),
        ([1, 1, 2, 2, 3, 3], 2),
        ([1, 1, 2, 2, 3, 3], 0),
    ],
)
def test_duplicates_absent_value_returns_minus_one(arr, x):
    assert find_in_sorted(arr, x) == -1


def test_all_equal_list_of_length_ten():
    arr = [4] * 10
    i = find_in_sorted(arr, 4)
    assert 0 <= i < 10
    assert arr[i] == 4
    assert find_in_sorted(arr, 3) == -1
    assert find_in_sorted(arr, 5) == -1


# --- Input preservation and types -------------------------------------------

def test_input_list_is_not_mutated():
    arr = [1, 3, 5, 7, 9, 11]
    snapshot = list(arr)
    find_in_sorted(arr, 7)
    find_in_sorted(arr, 4)
    assert arr == snapshot


def test_returns_int_type():
    arr = [10, 20, 30]
    assert type(find_in_sorted(arr, 20)) is int
    assert type(find_in_sorted(arr, 25)) is int


# --- Error conditions -------------------------------------------------------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)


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
