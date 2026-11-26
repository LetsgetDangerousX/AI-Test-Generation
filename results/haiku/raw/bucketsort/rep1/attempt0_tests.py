import random

import pytest

from bucketsort import bucketsort


# ---------- Normal cases with exact expected values ----------

@pytest.mark.parametrize(
    "arr, k, expected",
    [
        ([3, 1, 2], 4, [1, 2, 3]),
        ([0, 1, 2, 3], 4, [0, 1, 2, 3]),
        ([3, 2, 1, 0], 4, [0, 1, 2, 3]),
        ([2, 0, 2, 1, 0], 3, [0, 0, 1, 2, 2]),
        ([5, 5, 5], 6, [5, 5, 5]),
        ([1, 0, 1, 0, 1], 2, [0, 0, 1, 1, 1]),
        ([4, 4, 0, 0, 2, 2], 5, [0, 0, 2, 2, 4, 4]),
    ],
)
def test_exact_output_normal_cases(arr, k, expected):
    assert bucketsort(arr, k) == expected


# ---------- Edge cases: empty, single element, trivial k ----------

def test_empty_list_with_positive_k_returns_empty_list():
    assert bucketsort([], 5) == []


def test_empty_list_with_k_zero_returns_empty_list():
    assert bucketsort([], 0) == []


def test_single_element():
    assert bucketsort([7], 10) == [7]


def test_single_zero_with_k_one():
    assert bucketsort([0], 1) == [0]


def test_all_zeros_with_k_one():
    assert bucketsort([0, 0, 0, 0], 1) == [0, 0, 0, 0]


def test_k_one_many_zeros_preserves_length():
    arr = [0] * 50
    result = bucketsort(arr, 1)
    assert len(result) == 50
    assert result == [0] * 50


def test_all_identical_values():
    assert bucketsort([4] * 10, 5) == [4] * 10


def test_already_sorted_input():
    arr = [0, 1, 2, 3, 4, 5]
    assert bucketsort(arr, 6) == [0, 1, 2, 3, 4, 5]


def test_reverse_sorted_input():
    arr = [5, 4, 3, 2, 1, 0]
    assert bucketsort(arr, 6) == [0, 1, 2, 3, 4, 5]


def test_unused_buckets_are_skipped():
    # Most buckets are empty; only 0, 9 and 4 contribute.
    assert bucketsort([9, 0, 4], 10) == [0, 4, 9]


# ---------- Boundary values ----------

def test_maximum_allowed_value_k_minus_one():
    assert bucketsort([9, 9, 0], 10) == [0, 9, 9]


def test_minimum_value_zero_only_appears_first():
    assert bucketsort([3, 0, 2, 0], 4) == [0, 0, 2, 3]


def test_large_k_with_few_elements():
    k = 100_000
    assert bucketsort([99_999, 0, 50_000], k) == [0, 50_000, 99_999]


def test_k_equals_two_boundary():
    assert bucketsort([1, 0, 1], 2) == [0, 1, 1]


# ---------- Output properties ----------

@pytest.mark.parametrize("arr, k", [
    ([3, 1, 2], 4),
    ([0, 0, 0], 1),
    ([2, 2, 1, 1, 0], 3),
])
def test_output_is_a_list(arr, k):
    assert isinstance(bucketsort(arr, k), list)


@pytest.mark.parametrize("arr, k", [
    ([3, 1, 2, 3], 4),
    ([9, 8, 7, 0, 0, 0], 10),
    ([1], 2),
])
def test_output_length_matches_input_length(arr, k):
    assert len(bucketsort(arr, k)) == len(arr)


@pytest.mark.parametrize("arr, k", [
    ([3, 1, 2, 3], 4),
    ([9, 8, 7, 0, 0, 0], 10),
    ([2, 2, 1], 3),
])
def test_output_is_permutation_of_input(arr, k):
    result = bucketsort(arr, k)
    assert sorted(result) == sorted(arr)


def test_input_list_is_not_mutated():
    arr = [3, 1, 2, 1]
    snapshot = list(arr)
    bucketsort(arr, 4)
    assert arr == snapshot


def test_tuple_input_is_accepted():
    assert bucketsort((2, 0, 1), 3) == [0, 1, 2]


def test_repeated_calls_are_independent():
    arr = [2, 1, 0]
    first = bucketsort(arr, 3)
    second = bucketsort(arr, 3)
    assert first == second == [0, 1, 2]
    first.append(99)
    assert bucketsort(arr, 3) == [0, 1, 2]


# ---------- Comparison against sorted() with fixed seed ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 42])
def test_matches_builtin_sorted_on_seeded_random_inputs(seed):
    rng = random.Random(seed)
    k = rng.randint(1, 50)
    arr = [rng.randrange(k) for _ in range(rng.randint(0, 200))]
    assert bucketsort(arr, k) == sorted(arr)


def test_larger_input_matches_sorted():
    rng = random.Random(12345)
    k = 100
    arr = [rng.randrange(k) for _ in range(10_000)]
    assert bucketsort(arr, k) == sorted(arr)


def test_bucket_counts_are_correct_for_duplicates():
    rng = random.Random(7)
    k = 10
    arr = [rng.randrange(k) for _ in range(1000)]
    result = bucketsort(arr, k)
    for value in range(k):
        assert result.count(value) == arr.count(value)


# ---------- Error conditions (precondition violations) ----------

def test_value_equal_to_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([3], 3)


def test_value_greater_than_k_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0, 5, 1], 4)


def test_nonempty_input_with_k_zero_raises_index_error():
    with pytest.raises(IndexError):
        bucketsort([0], 0)


def test_non_integer_value_raises_type_error():
    with pytest.raises(TypeError):
        bucketsort([1.5], 3)
