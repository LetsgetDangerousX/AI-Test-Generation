import itertools
import threading

import pytest

from find_first_in_sorted import find_first_in_sorted


TIMEOUT_SECONDS = 2.0


def find(arr, x):
    """Call the function in a daemon thread so an infinite loop fails the test
    instead of hanging the whole run."""
    outcome = {}

    def target():
        try:
            outcome["value"] = find_first_in_sorted(arr, x)
        except BaseException as exc:  # re-raised in the main thread below
            outcome["error"] = exc

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(TIMEOUT_SECONDS)
    if worker.is_alive():
        pytest.fail(f"find_first_in_sorted did not return within {TIMEOUT_SECONDS}s")
    if "error" in outcome:
        raise outcome["error"]
    return outcome["value"]


def reference(arr, x):
    """Obvious linear-scan oracle for the lowest index of x."""
    for i, v in enumerate(arr):
        if v == x:
            return i
    return -1


# ---------------------------------------------------------------------------
# Spec example and basic found / not-found cases
# ---------------------------------------------------------------------------

def test_spec_example_returns_first_of_duplicate_run():
    assert find([3, 4, 5, 5, 5, 5, 6], 5) == 2


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 3], 1, 0),
        ([1, 2, 3], 2, 1),
        ([1, 2, 3], 3, 2),
        ([1, 2, 3, 4, 5], 4, 3),
        ([1, 2, 3, 4, 5], 5, 4),
    ],
)
def test_unique_values_return_their_index(arr, x, expected):
    assert find(arr, x) == expected


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([1, 2, 2, 3], 2, 1),
        ([2, 2, 2, 2], 2, 0),
        ([1, 1, 1, 2], 1, 0),
        ([1, 2, 2, 2], 2, 1),
        ([0, 0, 1, 1, 2, 2], 1, 2),
        ([0, 0, 1, 1, 2, 2], 2, 4),
        ([0, 0, 1, 1, 2, 2], 0, 0),
    ],
)
def test_duplicates_return_lowest_index(arr, x, expected):
    assert find(arr, x) == expected


@pytest.mark.parametrize(
    "arr, x",
    [
        ([1, 3, 5, 7], 2),
        ([1, 3, 5, 7], 4),
        ([1, 3, 5, 7], 6),
        ([1, 3, 5, 7], 0),
        ([1, 3, 5, 7], 8),
        ([1, 3, 5, 7], -100),
        ([1, 3, 5, 7], 100),
    ],
)
def test_absent_values_return_minus_one(arr, x):
    assert find(arr, x) == -1


# ---------------------------------------------------------------------------
# Empty and single-element inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("x", [0, 1, -1, 5, 10**18])
def test_empty_list_returns_minus_one(x):
    assert find([], x) == -1


def test_single_element_found():
    assert find([7], 7) == 0


@pytest.mark.parametrize("x", [6, 8, -7, 0])
def test_single_element_not_found(x):
    assert find([7], x) == -1


@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 16])
def test_all_equal_single_run_returns_zero(n):
    assert find([9] * n, 9) == 0


@pytest.mark.parametrize("n", [2, 3, 4, 5, 8, 16])
def test_all_equal_list_absent_value_returns_minus_one(n):
    assert find([9] * n, 8) == -1
    assert find([9] * n, 10) == -1


# ---------------------------------------------------------------------------
# Boundary positions: first, last, and length-boundary sizes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_unique_sorted_list_every_index_found(n):
    arr = list(range(n))
    for i in range(n):
        assert find(arr, i) == i, f"n={n}, index={i}"
    assert find(arr, -1) == -1
    assert find(arr, n) == -1


def test_length_two_first_element_found():
    assert find([1, 2], 1) == 0


def test_length_two_last_element_found():
    assert find([1, 2], 2) == 1


def test_length_two_equal_elements_return_zero():
    assert find([4, 4], 4) == 0


def test_last_element_unique_is_found():
    assert find([1, 2, 3, 4, 5, 6, 7, 8, 9], 9) == 8


def test_first_element_unique_is_found():
    assert find([0, 2, 4, 6, 8, 10], 0) == 0


def test_value_just_below_first_element_absent():
    assert find([5, 6, 7], 4) == -1


def test_value_just_above_last_element_absent():
    assert find([5, 6, 7], 8) == -1


@pytest.mark.parametrize(
    "arr, x, expected",
    [
        ([5, 5, 5, 6], 5, 0),          # run at the very start, found by midpoint search
        ([4, 6, 6, 6], 6, 1),          # run at the very end, not at the midpoint
        ([1, 2, 3, 3, 3, 3, 3, 3], 3, 2),  # run spanning the midpoint
        ([1, 1, 2, 3, 4, 5, 6, 7], 1, 0),  # duplicate at index 0 and 1 only
        ([1, 2, 3, 4, 5, 7, 7], 7, 5),     # duplicate pair at the end
    ],
)
def test_duplicate_runs_at_various_positions(arr, x, expected):
    assert find(arr, x) == expected


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 17])
def test_run_of_value_ending_at_last_index(n):
    # Unique prefix followed by a run that reaches the last index.
    arr = list(range(n - 1)) + [n + 10]
    assert find(arr, n + 10) == n - 1
    arr2 = [0] + [5] * (n - 1)
    assert find(arr2, 5) == 1


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 17])
def test_run_of_value_starting_at_index_zero(n):
    arr = [2] * n + [3]
    assert find(arr, 2) == 0
    assert find(arr, 3) == n


# ---------------------------------------------------------------------------
# Negative numbers and extreme magnitudes
# ---------------------------------------------------------------------------

def test_negative_duplicates_return_lowest_index():
    assert find([-5, -3, -3, 0, 2], -3) == 1


def test_negative_absent_value_returns_minus_one():
    assert find([-5, -3, -3, 0, 2], -4) == -1


def test_zero_crossing_duplicates():
    assert find([-2, -1, 0, 0, 0, 1], 0) == 2


def test_huge_magnitude_values():
    big = 2**63
    arr = [-big, 0, big - 1, big - 1, big + 5]
    assert find(arr, -big) == 0
    assert find(arr, big - 1) == 2
    assert find(arr, big + 5) == 4
    assert find(arr, big) == -1


# ---------------------------------------------------------------------------
# Exhaustive comparison against the oracle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", list(range(0, 9)))
def test_exhaustive_small_sorted_lists_match_reference(n):
    # All non-decreasing lists of length n drawn from values 0..3.
    for combo in itertools.combinations_with_replacement(range(4), n):
        arr = list(combo)
        for x in range(-1, 5):
            assert find(arr, x) == reference(arr, x), f"arr={arr}, x={x}"


# ---------------------------------------------------------------------------
# Larger inputs
# ---------------------------------------------------------------------------

def test_large_input_with_runs_of_four():
    arr = [i // 4 for i in range(200_000)]  # values 0..49999, each repeated 4 times
    assert find(arr, 0) == 0
    assert find(arr, 1) == 4
    assert find(arr, 12345) == 4 * 12345
    assert find(arr, 49999) == 4 * 49999
    assert find(arr, 50000) == -1
    assert find(arr, -1) == -1


def test_large_input_unique_values_every_sampled_index():
    arr = list(range(0, 300_000, 3))  # 0, 3, 6, ... ; length 100_000
    last = len(arr) - 1
    for i in (0, 1, 2, 999, 50_000, 99_998, last):
        assert find(arr, arr[i]) == i
    assert find(arr, 1) == -1
    assert find(arr, 300_000) == -1


# ---------------------------------------------------------------------------
# Return type and input handling
# ---------------------------------------------------------------------------

def test_return_type_is_int_when_found():
    result = find([1, 2, 2, 3], 2)
    assert type(result) is int
    assert result == 1


def test_return_type_is_int_when_not_found():
    result = find([1, 2, 2, 3], 9)
    assert type(result) is int
    assert result == -1


def test_input_list_is_not_modified():
    arr = [1, 2, 2, 2, 3, 5, 8]
    snapshot = list(arr)
    find(arr, 2)
    find(arr, 4)
    assert arr == snapshot


def test_tuple_input_is_supported():
    assert find((1, 2, 2, 3), 2) == 1
    assert find((1, 2, 2, 3), 7) == -1


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        find(None, 1)
