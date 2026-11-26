import random

import pytest

from bucketsort import bucketsort


# ---------- Normal cases ----------

def test_basic_example():
    assert bucketsort([3, 1, 2, 0], 4) == [0, 1, 2, 3]


def test_unsorted_with_duplicates():
    assert bucketsort([4, 1, 3, 1, 4, 0, 2, 2], 5) == [0, 1, 1, 2, 2, 3, 4, 4]


def test_already_sorted():
    assert bucketsort([0, 1, 2, 3, 4], 5) == [0, 1, 2, 3, 4]


def test_reverse_sorted():
    assert bucketsort([4, 3, 2, 1, 0], 5) == [0, 1, 2, 3, 4]


def test_returns_list_type():
    result = bucketsort([2, 0, 1], 3)
    assert isinstance(result, list)


def test_example_from_spec_style_small_range():
    assert bucketsort([1, 0, 1, 0, 1], 2) == [0, 0, 1, 1, 1]


# ---------- Edge cases ----------

def test_empty_array_with_positive_k():
    assert bucketsort([], 5) == []


def test_empty_array_with_k_zero():
    assert bucketsort([], 0) == []


def test_empty_array_with_k_one():
    assert bucketsort([], 1) == []


def test_single_element():
    assert bucketsort([7], 10) == [7]


def test_single_element_zero():
    assert bucketsort([0], 1) == [0]


def test_k_one_all_zeros():
    assert bucketsort([0, 0, 0, 0], 1) == [0, 0, 0, 0]


def test_all_elements_equal():
    assert bucketsort([3, 3, 3, 3, 3], 4) == [3, 3, 3, 3, 3]


def test_all_elements_equal_at_zero():
    assert bucketsort([0] * 6, 10) == [0] * 6


def test_all_elements_equal_at_max_value():
    assert bucketsort([9] * 4, 10) == [9] * 4


def test_k_larger_than_needed_with_gaps():
    assert bucketsort([50, 2, 49, 2], 100) == [2, 2, 49, 50]


def test_many_empty_buckets_between_values():
    assert bucketsort([0, 99], 100) == [0, 99]


def test_output_length_matches_input_length():
    arr = [5, 1, 5, 0, 3, 3, 2]
    assert len(bucketsort(arr, 6)) == len(arr)


def test_output_is_permutation_of_input():
    arr = [2, 7, 2, 0, 9, 4, 4]
    assert sorted(bucketsort(arr, 10)) == sorted(arr)


# ---------- Boundary values ----------

def test_minimum_value_zero_included():
    assert bucketsort([0, 3, 0, 2], 4) == [0, 0, 2, 3]


def test_maximum_value_k_minus_one_included():
    assert bucketsort([2, 3, 3, 0], 4) == [0, 2, 3, 3]


def test_boundary_values_only():
    assert bucketsort([4, 0, 4, 0], 5) == [0, 0, 4, 4]


def test_largest_valid_value_with_k_two():
    assert bucketsort([1, 1, 0], 2) == [0, 1, 1]


@pytest.mark.parametrize("k", [1, 2, 3, 10, 100])
def test_each_bucket_value_appears_once(k):
    arr = list(range(k))
    random.Random(k).shuffle(arr)
    assert bucketsort(arr, k) == list(range(k))


@pytest.mark.parametrize("k", [1, 2, 5, 17])
def test_single_value_repeated_at_each_boundary(k):
    assert bucketsort([k - 1] * 3, k) == [k - 1] * 3
    assert bucketsort([0] * 3, k) == [0] * 3


# ---------- Input not mutated ----------

def test_input_list_not_mutated():
    arr = [3, 1, 2, 0]
    snapshot = list(arr)
    bucketsort(arr, 4)
    assert arr == snapshot


def test_returns_new_list_object():
    arr = [1, 0]
    result = bucketsort(arr, 2)
    assert result is not arr


def test_repeated_calls_are_independent():
    arr = [2, 1, 0]
    first = bucketsort(arr, 3)
    second = bucketsort(arr, 3)
    assert first == second == [0, 1, 2]
    assert first is not second


# ---------- Error conditions ----------

def test_value_equal_to_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([3], 3)


def test_value_greater_than_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0, 5, 1], 3)


def test_nonempty_array_with_k_zero_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


def test_error_raised_for_out_of_range_among_valid_values():
    with pytest.raises(IndexError):
        bucketsort([0, 1, 2, 3, 4, 5], 5)


# ---------- Comparison with reference sort (fixed seed) ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_matches_builtin_sorted_random_small(seed):
    rng = random.Random(seed)
    k = rng.randint(1, 50)
    arr = [rng.randrange(k) for _ in range(rng.randint(0, 200))]
    assert bucketsort(arr, k) == sorted(arr)


def test_matches_builtin_sorted_moderate_size():
    rng = random.Random(12345)
    k = 1000
    arr = [rng.randrange(k) for _ in range(5000)]
    assert bucketsort(arr, k) == sorted(arr)


def test_matches_builtin_sorted_all_values_present():
    rng = random.Random(99)
    k = 20
    arr = list(range(k)) * 3
    rng.shuffle(arr)
    assert bucketsort(arr, k) == sorted(arr)
