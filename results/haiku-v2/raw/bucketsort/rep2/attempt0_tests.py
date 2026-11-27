import random

import pytest

from bucketsort import bucketsort


# ---------- Empty and minimal inputs ----------

@pytest.mark.parametrize("k", [0, 1, 2, 5, 100])
def test_empty_list_returns_empty_list(k):
    assert bucketsort([], k) == []


def test_empty_list_with_k_zero_returns_empty_list():
    assert bucketsort([], 0) == []


@pytest.mark.parametrize("value,k", [(0, 1), (0, 2), (4, 5), (9, 10), (99, 100)])
def test_single_element(value, k):
    assert bucketsort([value], k) == [value]


def test_single_zero_with_k_one():
    assert bucketsort([0], 1) == [0]


# ---------- Small exact cases ----------

@pytest.mark.parametrize(
    "arr,k,expected",
    [
        ([1, 0], 2, [0, 1]),
        ([0, 1], 2, [0, 1]),
        ([2, 1, 0], 3, [0, 1, 2]),
        ([0, 0, 0], 1, [0, 0, 0]),
        ([1, 1, 1], 2, [1, 1, 1]),
        ([3, 1, 3, 0, 2], 4, [0, 1, 2, 3, 3]),
        ([5, 5, 0, 0, 3], 6, [0, 0, 3, 5, 5]),
        ([4, 4, 4, 1], 5, [1, 4, 4, 4]),
    ],
)
def test_small_exact_outputs(arr, k, expected):
    assert bucketsort(arr, k) == expected


# ---------- Ordering patterns ----------

def test_already_sorted_input():
    arr = list(range(10))
    assert bucketsort(arr, 10) == list(range(10))


def test_reverse_sorted_input():
    arr = list(range(9, -1, -1))
    assert bucketsort(arr, 10) == list(range(10))


def test_all_elements_equal():
    assert bucketsort([7] * 50, 10) == [7] * 50


def test_all_zeros():
    assert bucketsort([0] * 20, 3) == [0] * 20


def test_all_max_value():
    assert bucketsort([4] * 20, 5) == [4] * 20


def test_many_duplicates_grouped_correctly():
    arr = [2, 0, 2, 1, 0, 2, 1, 0]
    assert bucketsort(arr, 3) == [0, 0, 0, 1, 1, 2, 2, 2]


def test_sparse_values_with_large_k():
    arr = [999, 0, 500, 0, 999]
    assert bucketsort(arr, 1000) == [0, 0, 500, 999, 999]


def test_missing_values_are_not_emitted():
    # Values 1, 3 and 5 never appear; they must not show up in the output.
    result = bucketsort([4, 0, 2, 4], 6)
    assert result == [0, 2, 4, 4]


# ---------- Boundary values ----------

def test_minimum_value_zero_is_handled():
    assert bucketsort([0, 3, 0], 4) == [0, 0, 3]


def test_maximum_allowed_value_k_minus_one_is_handled():
    k = 8
    assert bucketsort([7, 0, 7], k) == [0, 7, 7]


def test_k_one_only_allows_zero():
    assert bucketsort([0, 0, 0, 0], 1) == [0, 0, 0, 0]


def test_k_equal_to_length_permutation():
    arr = [3, 1, 0, 2]
    assert bucketsort(arr, 4) == [0, 1, 2, 3]


def test_value_k_minus_one_at_top_of_range_with_others():
    k = 5
    arr = [4, 4, 0, 1, 4]
    assert bucketsort(arr, k) == [0, 1, 4, 4, 4]


# ---------- Output properties ----------

@pytest.mark.parametrize("k", [1, 2, 3, 10, 50])
def test_output_is_nondecreasing(k):
    rng = random.Random(1234 + k)
    arr = [rng.randrange(k) for _ in range(200)]
    result = bucketsort(arr, k)
    assert all(result[i] <= result[i + 1] for i in range(len(result) - 1))


@pytest.mark.parametrize("k", [1, 2, 3, 10, 50])
def test_output_length_matches_input(k):
    rng = random.Random(99 + k)
    arr = [rng.randrange(k) for _ in range(137)]
    assert len(bucketsort(arr, k)) == 137


@pytest.mark.parametrize("k", [1, 2, 3, 10, 50])
def test_output_is_permutation_of_input(k):
    rng = random.Random(555 + k)
    arr = [rng.randrange(k) for _ in range(200)]
    result = bucketsort(arr, k)
    assert sorted(result) == sorted(arr)


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 42])
def test_matches_builtin_sorted_on_random_inputs(seed):
    rng = random.Random(seed)
    k = 25
    arr = [rng.randrange(k) for _ in range(300)]
    assert bucketsort(arr, k) == sorted(arr)


def test_matches_sorted_for_each_count_of_values():
    # Each value 0..4 appears a different number of times.
    arr = [0] * 1 + [1] * 3 + [2] * 0 + [3] * 5 + [4] * 2
    random.Random(7).shuffle(arr)
    assert bucketsort(arr, 5) == [0, 1, 1, 1, 3, 3, 3, 3, 3, 4, 4]


# ---------- Input handling ----------

def test_input_list_is_not_mutated():
    arr = [3, 1, 2, 0]
    snapshot = list(arr)
    bucketsort(arr, 4)
    assert arr == snapshot


def test_returns_a_new_list_object():
    arr = [1, 0]
    result = bucketsort(arr, 2)
    assert result is not arr


def test_returns_list_type():
    assert isinstance(bucketsort([1, 0, 1], 2), list)


def test_tuple_input_is_accepted():
    assert bucketsort((2, 0, 1), 3) == [0, 1, 2]


def test_repeated_calls_are_independent():
    arr = [2, 1, 0]
    first = bucketsort(arr, 3)
    second = bucketsort(arr, 3)
    assert first == second == [0, 1, 2]
    first.append(99)
    assert bucketsort(arr, 3) == [0, 1, 2]


# ---------- Error conditions ----------

def test_value_equal_to_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([3], 3)


def test_value_greater_than_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0, 5, 1], 3)


def test_nonempty_input_with_k_zero_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


def test_float_value_raises_type_error():
    with pytest.raises(TypeError):
        bucketsort([1.0, 0], 2)


def test_string_value_raises_type_error():
    with pytest.raises(TypeError):
        bucketsort(["1"], 2)


# ---------- Moderate-size stress (fast) ----------

def test_large_input_sorted_correctly():
    rng = random.Random(2024)
    k = 100
    arr = [rng.randrange(k) for _ in range(20000)]
    assert bucketsort(arr, k) == sorted(arr)


def test_large_k_small_input_sorted_correctly():
    rng = random.Random(77)
    k = 50000
    arr = [rng.randrange(k) for _ in range(500)]
    assert bucketsort(arr, k) == sorted(arr)
