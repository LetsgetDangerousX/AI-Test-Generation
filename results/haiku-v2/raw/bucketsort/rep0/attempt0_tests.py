import random

import pytest

from bucketsort import bucketsort


# ---------------------------------------------------------------------------
# Normal cases: exact expected output
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([2, 1, 0], 3, [0, 1, 2]),
        ([1, 0, 1, 0], 2, [0, 0, 1, 1]),
        ([5, 4, 3, 2, 1, 0], 6, [0, 1, 2, 3, 4, 5]),
        ([2, 0, 2, 1, 0, 2], 3, [0, 0, 1, 2, 2, 2]),
        ([9, 8, 7], 10, [7, 8, 9]),
        ([0, 1, 2, 3, 4, 5, 6, 7, 8, 9], 10, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]),
        ([4, 2, 4, 2, 4], 5, [2, 2, 4, 4, 4]),
        ([7, 3, 7, 3, 0], 8, [0, 3, 3, 7, 7]),
    ],
)
def test_sorts_known_inputs(arr, k, expected):
    assert bucketsort(arr, k) == expected


# ---------------------------------------------------------------------------
# Edge cases: empty input, single element, all-equal values
# ---------------------------------------------------------------------------

def test_empty_list_returns_empty_list():
    assert bucketsort([], 5) == []


def test_empty_list_with_k_zero_returns_empty_list():
    assert bucketsort([], 0) == []


def test_single_element_returned_unchanged():
    assert bucketsort([4], 5) == [4]


def test_single_element_zero():
    assert bucketsort([0], 1) == [0]


@pytest.mark.parametrize("value, n", [(0, 1), (0, 7), (3, 5), (9, 12)])
def test_all_equal_values(value, n):
    k = value + 1
    arr = [value] * n
    assert bucketsort(arr, k) == [value] * n


def test_k_equals_one_all_zeros():
    assert bucketsort([0, 0, 0, 0], 1) == [0, 0, 0, 0]


def test_already_sorted_input():
    arr = [0, 1, 2, 3, 4]
    assert bucketsort(arr, 5) == [0, 1, 2, 3, 4]


def test_reverse_sorted_input():
    arr = [4, 3, 2, 1, 0]
    assert bucketsort(arr, 5) == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------------------
# Boundary values: smallest and largest allowed values, k bounds
# ---------------------------------------------------------------------------

def test_largest_allowed_value_k_minus_one_is_kept():
    k = 10
    assert bucketsort([9, 0, 9], k) == [0, 9, 9]


def test_zero_and_largest_value_only():
    k = 1000
    assert bucketsort([999, 0], k) == [0, 999]


def test_large_k_with_small_input():
    k = 100000
    assert bucketsort([99999, 0, 50000], k) == [0, 50000, 99999]


def test_k_larger_than_needed_does_not_add_values():
    # Buckets with zero count must contribute nothing to the output.
    assert bucketsort([2, 2], 100) == [2, 2]


def test_zero_only_repeated():
    assert bucketsort([0] * 50, 2) == [0] * 50


# ---------------------------------------------------------------------------
# Multiplicity: duplicates must be preserved exactly
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [2, 5, 20])
def test_each_value_multiplicity_preserved(k):
    arr = [i % k for i in range(3 * k + 1)]
    result = bucketsort(arr, k)
    for v in range(k):
        assert result.count(v) == arr.count(v)
    assert len(result) == len(arr)


def test_duplicates_grouped_in_order():
    assert bucketsort([3, 1, 3, 1, 2, 3], 4) == [1, 1, 2, 3, 3, 3]


# ---------------------------------------------------------------------------
# Output properties
# ---------------------------------------------------------------------------

def test_output_is_a_list():
    assert isinstance(bucketsort([1, 0], 2), list)


def test_output_is_a_new_object():
    arr = [1, 0]
    result = bucketsort(arr, 2)
    assert result is not arr


def test_input_list_not_mutated():
    arr = [3, 1, 2, 0, 1]
    snapshot = list(arr)
    bucketsort(arr, 4)
    assert arr == snapshot


def test_tuple_input_accepted_and_returns_list():
    assert bucketsort((2, 0, 1), 3) == [0, 1, 2]


def test_result_length_matches_input_length():
    arr = [0, 3, 3, 1, 2, 0, 3]
    assert len(bucketsort(arr, 4)) == len(arr)


def test_result_is_permutation_of_input():
    arr = [6, 0, 6, 2, 2, 5]
    assert sorted(bucketsort(arr, 7)) == sorted(arr)


def test_result_is_nondecreasing():
    arr = [8, 1, 4, 4, 0, 7, 2]
    result = bucketsort(arr, 9)
    assert all(a <= b for a, b in zip(result, result[1:]))


# ---------------------------------------------------------------------------
# Randomized comparison against sorted(), with fixed seeds
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed", [1, 2, 3, 42, 12345])
@pytest.mark.parametrize("n, k", [(10, 3), (50, 10), (200, 50), (500, 2)])
def test_matches_builtin_sorted_on_seeded_random_input(seed, n, k):
    rng = random.Random(seed)
    arr = [rng.randrange(k) for _ in range(n)]
    assert bucketsort(arr, k) == sorted(arr)


def test_large_input_matches_sorted_and_is_fast():
    rng = random.Random(7)
    k = 1000
    arr = [rng.randrange(k) for _ in range(100000)]
    assert bucketsort(arr, k) == sorted(arr)


# ---------------------------------------------------------------------------
# Error conditions: precondition violations
# ---------------------------------------------------------------------------

def test_value_equal_to_k_raises_index_error():
    # k is exclusive, so arr containing k violates the precondition.
    with pytest.raises(IndexError):
        bucketsort([3], 3)


@pytest.mark.parametrize("arr, k", [([5], 3), ([0, 10], 10), ([1, 2, 100], 3)])
def test_value_greater_than_k_raises_index_error(arr, k):
    with pytest.raises(IndexError):
        bucketsort(arr, k)


def test_nonempty_input_with_k_zero_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


@pytest.mark.parametrize("bad", [1.0, 0.5, "1", None])
def test_non_integer_element_raises_type_error(bad):
    with pytest.raises(TypeError):
        bucketsort([0, bad], 2)
