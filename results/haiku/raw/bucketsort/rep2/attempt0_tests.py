import pytest
from bucketsort import bucketsort


# ---------- Normal cases ----------

def test_basic_unsorted_list():
    assert bucketsort([3, 1, 2], 4) == [1, 2, 3]


def test_example_with_duplicates():
    assert bucketsort([4, 2, 2, 8, 3, 3, 1], 9) == [1, 2, 2, 3, 3, 4, 8]


def test_already_sorted():
    assert bucketsort([0, 1, 2, 3], 4) == [0, 1, 2, 3]


def test_reverse_sorted():
    assert bucketsort([3, 2, 1, 0], 4) == [0, 1, 2, 3]


def test_all_equal_values():
    assert bucketsort([5, 5, 5, 5], 10) == [5, 5, 5, 5]


def test_many_duplicates_mixed():
    arr = [2, 0, 2, 1, 0, 2, 1, 0]
    assert bucketsort(arr, 3) == [0, 0, 0, 1, 1, 2, 2, 2]


def test_output_length_matches_input():
    arr = [7, 1, 4, 4, 0, 9, 3]
    assert len(bucketsort(arr, 10)) == len(arr)


def test_output_contains_same_multiset():
    arr = [6, 6, 1, 0, 3, 3, 3, 5]
    result = bucketsort(arr, 7)
    assert sorted(arr) == result


def test_does_not_mutate_input():
    arr = [3, 1, 2, 1]
    original = list(arr)
    bucketsort(arr, 4)
    assert arr == original


def test_returns_new_list_object():
    arr = [2, 1, 0]
    result = bucketsort(arr, 3)
    assert result is not arr


def test_returns_list_type():
    assert isinstance(bucketsort([1, 0], 2), list)


# ---------- Edge cases ----------

def test_empty_input_returns_empty_list():
    assert bucketsort([], 5) == []


def test_empty_input_with_k_zero():
    assert bucketsort([], 0) == []


def test_single_element():
    assert bucketsort([0], 1) == [0]


def test_single_element_nonzero_value():
    assert bucketsort([4], 10) == [4]


def test_k_one_all_zeros():
    assert bucketsort([0, 0, 0], 1) == [0, 0, 0]


def test_k_larger_than_max_value():
    assert bucketsort([1, 0], 100) == [0, 1]


# ---------- Boundary values ----------

def test_value_zero_is_included():
    assert bucketsort([0, 3, 0], 4) == [0, 0, 3]


def test_maximum_allowed_value_k_minus_one():
    assert bucketsort([9, 0, 9], 10) == [0, 9, 9]


def test_max_value_at_end_of_buckets():
    assert bucketsort([2, 2, 0], 3) == [0, 2, 2]


def test_min_value_at_front_of_buckets():
    assert bucketsort([1, 2, 1], 3) == [1, 1, 2]


def test_two_buckets_only():
    assert bucketsort([1, 0, 1, 0, 0], 2) == [0, 0, 0, 1, 1]


# ---------- Stability / integer-only behavior ----------

@pytest.mark.parametrize("arr,k,expected", [
    ([1], 2, [1]),
    ([0, 1], 2, [0, 1]),
    ([1, 0], 2, [0, 1]),
    ([1, 1, 0, 0], 2, [0, 0, 1, 1]),
])
def test_small_inputs_parametrized(arr, k, expected):
    assert bucketsort(arr, k) == expected


@pytest.mark.parametrize("n", [1, 2, 5, 10, 50])
def test_descending_sequences_of_various_lengths(n):
    arr = list(range(n - 1, -1, -1))
    assert bucketsort(arr, n) == list(range(n))


@pytest.mark.parametrize("n", [1, 2, 5, 10, 50])
def test_ascending_sequences_of_various_lengths(n):
    arr = list(range(n))
    assert bucketsort(arr, n) == list(range(n))


def test_result_elements_are_ints():
    result = bucketsort([3, 1, 2], 4)
    assert all(isinstance(x, int) for x in result)


# ---------- Larger deterministic inputs ----------

def test_large_deterministic_input():
    # Fixed, deterministic pseudo-random sequence without using the random module.
    k = 50
    arr = [(i * 37 + 11) % k for i in range(1000)]
    result = bucketsort(arr, k)
    assert result == sorted(arr)
    assert len(result) == 1000


def test_large_all_same_value():
    arr = [17] * 500
    assert bucketsort(arr, 20) == [17] * 500


def test_large_sparse_range():
    k = 1000
    arr = [999, 0, 500, 0, 999, 250]
    assert bucketsort(arr, k) == [0, 0, 250, 500, 999, 999]


# ---------- Error conditions ----------

def test_value_equal_to_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([3], 3)


def test_value_greater_than_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([5, 1], 3)


def test_nonempty_input_with_k_zero_raises():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


def test_negative_value_raises_index_error_or_wrong():
    # Negative values violate the precondition; the implementation must not
    # silently return a result that looks valid. Either it raises, or it
    # cannot produce a correct sorted multiset of the input.
    try:
        result = bucketsort([-1, 1], 3)
    except (IndexError, ValueError):
        return
    assert sorted([-1, 1]) != result or len(result) != 2


def test_negative_k_yields_empty_bucket_list_for_empty_input():
    # With k negative, [0] * k is [], so empty input still returns [].
    assert bucketsort([], -3) == []


def test_negative_k_with_nonempty_input_raises():
    with pytest.raises(IndexError):
        bucketsort([0], -1)
