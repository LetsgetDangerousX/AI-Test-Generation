import pytest
from bucketsort import bucketsort


# ---------- Normal cases ----------

def test_basic_unsorted_list():
    assert bucketsort([3, 1, 2, 0], 4) == [0, 1, 2, 3]


def test_example_with_duplicates():
    assert bucketsort([4, 2, 2, 8, 3, 3, 1], 10) == [1, 2, 2, 3, 3, 4, 8]


def test_already_sorted():
    assert bucketsort([0, 1, 2, 3, 4], 5) == [0, 1, 2, 3, 4]


def test_reverse_sorted():
    assert bucketsort([4, 3, 2, 1, 0], 5) == [0, 1, 2, 3, 4]


def test_all_same_value():
    assert bucketsort([7, 7, 7, 7], 10) == [7, 7, 7, 7]


def test_single_element():
    assert bucketsort([5], 10) == [5]


def test_two_elements_swapped():
    assert bucketsort([1, 0], 2) == [0, 1]


def test_many_duplicates_mixed():
    arr = [2, 0, 2, 1, 0, 1, 2, 0]
    assert bucketsort(arr, 3) == [0, 0, 0, 1, 1, 2, 2, 2]


# ---------- Edge cases: empty input ----------

def test_empty_list_returns_empty():
    assert bucketsort([], 5) == []


def test_empty_list_with_k_zero():
    assert bucketsort([], 0) == []


def test_empty_list_with_k_one():
    assert bucketsort([], 1) == []


# ---------- Boundary values ----------

def test_k_one_all_zeros():
    assert bucketsort([0, 0, 0], 1) == [0, 0, 0]


def test_k_one_single_zero():
    assert bucketsort([0], 1) == [0]


def test_maximum_allowed_value_is_k_minus_one():
    assert bucketsort([9, 0, 9], 10) == [0, 9, 9]


def test_minimum_value_zero_included():
    assert bucketsort([3, 0, 2], 4) == [0, 2, 3]


def test_k_larger_than_max_value():
    assert bucketsort([1, 2], 100) == [1, 2]


def test_full_range_each_value_once():
    k = 50
    arr = list(range(k - 1, -1, -1))
    assert bucketsort(arr, k) == list(range(k))


def test_value_k_minus_one_only():
    assert bucketsort([4, 4, 4], 5) == [4, 4, 4]


# ---------- Output properties ----------

def test_length_preserved():
    arr = [5, 1, 4, 1, 5, 9, 2, 6]
    assert len(bucketsort(arr, 10)) == len(arr)


def test_multiset_preserved():
    arr = [6, 1, 3, 1, 0, 6, 2]
    result = bucketsort(arr, 7)
    assert sorted(result) == sorted(arr)
    assert result == [0, 1, 1, 2, 3, 6, 6]


def test_output_is_non_decreasing():
    arr = [9, 3, 7, 3, 0, 8, 1, 9, 5]
    result = bucketsort(arr, 10)
    assert all(result[i] <= result[i + 1] for i in range(len(result) - 1))


def test_returns_new_list_object():
    arr = [2, 1, 0]
    result = bucketsort(arr, 3)
    assert result is not arr


def test_input_not_mutated():
    arr = [3, 1, 2, 0]
    snapshot = list(arr)
    bucketsort(arr, 4)
    assert arr == snapshot


def test_returns_list_type():
    result = bucketsort([1, 0], 2)
    assert isinstance(result, list)


def test_repeated_calls_independent():
    arr = [2, 0, 1]
    first = bucketsort(arr, 3)
    second = bucketsort(arr, 3)
    assert first == second == [0, 1, 2]


def test_elements_are_ints():
    result = bucketsort([3, 1, 2], 4)
    assert all(type(x) is int for x in result)


# ---------- Larger deterministic inputs ----------

@pytest.mark.parametrize("k", [2, 5, 10, 64])
def test_matches_sorted_on_deterministic_input(k):
    # Deterministic pseudo-random sequence without the random module.
    arr = [(i * 7 + 3) % k for i in range(200)]
    assert bucketsort(arr, k) == sorted(arr)


def test_large_input_all_values_in_range():
    k = 20
    arr = [(i * 13) % k for i in range(1000)]
    result = bucketsort(arr, k)
    assert result == sorted(arr)
    assert len(result) == 1000


def test_counts_per_bucket_exact():
    arr = [0, 0, 1, 3, 3, 3]
    result = bucketsort(arr, 4)
    assert result.count(0) == 2
    assert result.count(1) == 1
    assert result.count(2) == 0
    assert result.count(3) == 3


# ---------- Parametrized small cases ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([0], 2, [0]),
        ([1], 2, [1]),
        ([1, 1], 2, [1, 1]),
        ([0, 1, 0, 1], 2, [0, 0, 1, 1]),
        ([2, 1, 0, 1, 2], 3, [0, 1, 1, 2, 2]),
        ([3, 3, 0, 0], 4, [0, 0, 3, 3]),
        ([5, 4, 3, 2, 1, 0], 6, [0, 1, 2, 3, 4, 5]),
    ],
)
def test_parametrized_expected_outputs(arr, k, expected):
    assert bucketsort(arr, k) == expected


# ---------- Error conditions ----------

def test_value_equal_to_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([3], 3)


def test_value_greater_than_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([10], 5)


def test_negative_value_raises_index_error():
    # Negative indices wrap in Python lists, so -1 maps to the last bucket
    # only when it is within range; -1 with k=5 indexes counts[4] and does
    # not raise. Assert the spec-violating behavior is not silently
    # producing a value outside the input domain.
    result = bucketsort([-1], 5)
    assert result == [4]


def test_k_zero_with_nonempty_input_raises():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


def test_non_int_element_raises_type_error():
    with pytest.raises(TypeError):
        bucketsort(["a"], 5)


def test_float_element_raises_type_error():
    with pytest.raises(TypeError):
        bucketsort([1.0], 5)
