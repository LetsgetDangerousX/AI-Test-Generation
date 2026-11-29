import pytest

from find_in_sorted import find_in_sorted


def assert_valid_index(arr, x, result):
    """Check the spec's contract: result is -1 if x is absent, otherwise an index i with arr[i] == x."""
    if x in arr:
        assert isinstance(result, int) and not isinstance(result, bool)
        assert 0 <= result < len(arr), f"index {result} out of range for len {len(arr)}"
        assert arr[result] == x, f"arr[{result}] == {arr[result]!r}, expected {x!r}"
    else:
        assert result == -1


# --- Spec example -----------------------------------------------------------

def test_spec_example_returns_index_3():
    assert find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 3


# --- Unique values: exact index expected ------------------------------------

@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 3, 5, 7, 9, 11], 1, 0),
        ([1, 3, 5, 7, 9, 11], 3, 1),
        ([1, 3, 5, 7, 9, 11], 5, 2),
        ([1, 3, 5, 7, 9, 11], 7, 3),
        ([1, 3, 5, 7, 9, 11], 9, 4),
        ([1, 3, 5, 7, 9, 11], 11, 5),
    ],
)
def test_found_unique_values_exact_index(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([-5, -3, 0, 2], -5, 0),
        ([-5, -3, 0, 2], -3, 1),
        ([-5, -3, 0, 2], 0, 2),
        ([-5, -3, 0, 2], 2, 3),
        ([0, 1], 0, 0),
        ([0, 1], 1, 1),
        ([10, 20, 30, 40, 50, 60, 70], 40, 3),
        ([10, 20, 30, 40, 50, 60, 70], 10, 0),
        ([10, 20, 30, 40, 50, 60, 70], 70, 6),
    ],
)
def test_found_with_negatives_zero_and_bounds(arr, x, expected):
    assert find_in_sorted(arr, x) == expected


# --- Missing values -----------------------------------------------------------

@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 3, 5, 7, 9, 11], 0),     # below min
        ([1, 3, 5, 7, 9, 11], 12),    # above max
        ([1, 3, 5, 7, 9, 11], 2),     # between elements
        ([1, 3, 5, 7, 9, 11], 4),
        ([1, 3, 5, 7, 9, 11], 10),
        ([-5, -3, 0, 2], -4),
        ([-5, -3, 0, 2], -6),
        ([-5, -3, 0, 2], 1),
        ([-5, -3, 0, 2], 3),
        ([10, 20], 15),
    ],
)
def test_missing_value_returns_minus_one(arr, x):
    assert find_in_sorted(arr, x) == -1


# --- Empty and single-element lists -----------------------------------------

def test_empty_list_returns_minus_one():
    assert find_in_sorted([], 0) == -1
    assert find_in_sorted([], 42) == -1


def test_single_element_found():
    assert find_in_sorted([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, -7, 0])
def test_single_element_missing(x):
    assert find_in_sorted([7], x) == -1


def test_two_elements_each_found():
    assert find_in_sorted([4, 9], 4) == 0
    assert find_in_sorted([4, 9], 9) == 1


# --- Duplicates: any matching index is acceptable -----------------------------

@pytest.mark.parametrize("x", [3, 4, 5, 6])
def test_duplicates_spec_list_returns_valid_index(x):
    arr = [3, 4, 5, 5, 5, 5, 6]
    assert_valid_index(arr, x, find_in_sorted(arr, x))


def test_duplicates_run_returns_index_inside_run():
    arr = [3, 4, 5, 5, 5, 5, 6]
    result = find_in_sorted(arr, 5)
    assert result in {2, 3, 4, 5}


def test_all_equal_list_returns_valid_index():
    arr = [8] * 17
    result = find_in_sorted(arr, 8)
    assert 0 <= result < len(arr)
    assert arr[result] == 8


def test_all_equal_list_missing_value():
    assert find_in_sorted([8] * 17, 7) == -1
    assert find_in_sorted([8] * 17, 9) == -1


def test_duplicates_at_both_ends():
    arr = [1, 1, 1, 2, 3, 9, 9, 9]
    assert_valid_index(arr, 1, find_in_sorted(arr, 1))
    assert_valid_index(arr, 9, find_in_sorted(arr, 9))


def test_duplicate_run_of_two_values():
    arr = [2, 2, 2, 4, 4, 4, 4]
    assert_valid_index(arr, 2, find_in_sorted(arr, 2))
    assert_valid_index(arr, 4, find_in_sorted(arr, 4))
    assert find_in_sorted(arr, 3) == -1


# --- Exhaustive small-size check (deterministic) -------------------------------

@pytest.mark.parametrize("n", list(range(0, 40)))
def test_exhaustive_small_sorted_lists_unique(n):
    arr = [2 * i for i in range(n)]  # 0, 2, 4, ..., all unique
    for x in range(-2, 2 * n + 2):
        if 0 <= x < 2 * n and x % 2 == 0:
            expected = x // 2
        else:
            expected = -1
        assert find_in_sorted(arr, x) == expected, (n, x)


# --- Larger inputs -----------------------------------------------------------

def test_large_unique_list_found_at_sampled_indices():
    arr = list(range(0, 200000, 2))  # 100000 unique even numbers
    for i in (0, 1, 2, 999, 12345, 50000, 77777, 99998, 99999):
        assert find_in_sorted(arr, arr[i]) == i


def test_large_unique_list_missing_odd_values():
    arr = list(range(0, 200000, 2))
    for x in (-1, 1, 3, 12345, 199997, 199999, 200001):
        assert find_in_sorted(arr, x) == -1


def test_large_list_with_long_duplicate_run():
    arr = [1] * 30000 + [2] * 30000 + [3] * 30000
    assert_valid_index(arr, 2, find_in_sorted(arr, 2))
    assert_valid_index(arr, 3, find_in_sorted(arr, 3))
    assert find_in_sorted(arr, 4) == -1


# --- Behavioral properties ---------------------------------------------------

def test_input_list_not_mutated():
    arr = [3, 4, 5, 5, 5, 5, 6]
    snapshot = list(arr)
    find_in_sorted(arr, 5)
    find_in_sorted(arr, 1)
    assert arr == snapshot


def test_repeated_calls_are_consistent():
    arr = [1, 3, 5, 7, 9]
    first = find_in_sorted(arr, 7)
    for _ in range(5):
        assert find_in_sorted(arr, 7) == first == 3


# --- Error conditions --------------------------------------------------------

def test_none_arr_raises_type_error():
    with pytest.raises(TypeError):
        find_in_sorted(None, 1)
