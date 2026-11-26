import random

import pytest

from quicksort import quicksort


# ---------- Normal cases with exact expected output ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([3, 1, 2], [1, 2, 3]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([2, 1], [1, 2]),
        ([1, 2], [1, 2]),
        ([10, -1, 0, 7, -5], [-5, -1, 0, 7, 10]),
        ([4, 2, 4, 1, 3], [1, 2, 3, 4, 4]),
        ([0, 0, 0], [0, 0, 0]),
        ([-3, -1, -2], [-3, -2, -1]),
    ],
)
def test_sorts_known_inputs(arr, expected):
    assert quicksort(arr) == expected


# ---------- Edge cases ----------

def test_empty_list_returns_empty_list():
    assert quicksort([]) == []


def test_single_element_returned_unchanged():
    assert quicksort([42]) == [42]


def test_single_negative_element():
    assert quicksort([-7]) == [-7]


def test_single_zero_element():
    assert quicksort([0]) == [0]


def test_two_equal_elements():
    assert quicksort([5, 5]) == [5, 5]


def test_all_equal_elements_keeps_count():
    assert quicksort([7] * 10) == [7] * 10


def test_pivot_is_maximum_with_duplicates():
    assert quicksort([9, 1, 9, 3, 9]) == [1, 3, 9, 9, 9]


def test_pivot_is_minimum_with_duplicates():
    assert quicksort([1, 5, 1, 3, 1]) == [1, 1, 1, 3, 5]


def test_duplicates_are_not_dropped():
    arr = [2, 2, 1, 2, 3, 2]
    result = quicksort(arr)
    assert result == [1, 2, 2, 2, 2, 3]
    assert len(result) == len(arr)


def test_mixed_sign_and_zero():
    assert quicksort([0, -1, 1, -1, 0, 1]) == [-1, -1, 0, 0, 1, 1]


def test_large_magnitude_ints():
    big = 10**18
    assert quicksort([big, -big, 0, 1, -1]) == [-big, -1, 0, 1, big]


def test_pivot_value_appears_once_among_others():
    assert quicksort([5, 3, 8, 1, 9, 2]) == [1, 2, 3, 5, 8, 9]


# ---------- Boundary and structural properties ----------

def test_sorted_input_stays_sorted():
    arr = list(range(200))
    assert quicksort(arr) == arr


def test_reverse_sorted_input():
    arr = list(range(199, -1, -1))
    assert quicksort(arr) == list(range(200))


def test_all_zeros_long_list():
    assert quicksort([0] * 500) == [0] * 500


def test_organ_pipe_pattern():
    arr = list(range(50)) + list(range(49, -1, -1))
    assert quicksort(arr) == sorted(arr)


def test_alternating_pattern():
    arr = [1, 0] * 25
    assert quicksort(arr) == [0] * 25 + [1] * 25


def test_result_is_a_list_for_list_input():
    assert isinstance(quicksort([2, 1]), list)


def test_result_is_new_object_for_single_element():
    arr = [3]
    result = quicksort(arr)
    assert result == [3]
    assert result is not arr


def test_result_is_new_object_for_multiple_elements():
    arr = [3, 1, 2]
    result = quicksort(arr)
    assert result is not arr


def test_input_list_not_mutated():
    arr = [5, 2, 9, 1, 5, 6]
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot


def test_input_not_mutated_when_sorted():
    arr = [1, 2, 3, 4]
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot


def test_empty_input_not_mutated():
    arr = []
    quicksort(arr)
    assert arr == []


def test_repeated_calls_are_consistent():
    arr = [3, 1, 4, 1, 5, 9, 2, 6]
    first = quicksort(arr)
    second = quicksort(arr)
    assert first == second == [1, 1, 2, 3, 4, 5, 6, 9]


def test_output_is_permutation_of_input():
    arr = [8, -2, 8, 0, 3, -2]
    result = quicksort(arr)
    assert sorted(result) == sorted(arr)
    assert len(result) == len(arr)


def test_output_is_nondecreasing():
    arr = [12, 3, 3, -4, 0, 99, -4]
    result = quicksort(arr)
    assert all(result[i] <= result[i + 1] for i in range(len(result) - 1))


# ---------- Tuple and other sequence inputs ----------

def test_tuple_input_returns_sorted_list():
    result = quicksort((3, 1, 2))
    assert result == [1, 2, 3]
    assert isinstance(result, list)


def test_empty_tuple_returns_empty_list():
    assert quicksort(()) == []


# ---------- Error and unusual conditions ----------

def test_none_input_returns_empty_list():
    # `not None` is True, so the implementation returns [].
    assert quicksort(None) == []


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        quicksort(5)


def test_list_with_none_element_raises_type_error():
    with pytest.raises(TypeError):
        quicksort([3, None, 1])


def test_list_with_mixed_types_raises_type_error():
    with pytest.raises(TypeError):
        quicksort([1, "a", 2])


# ---------- Deterministic randomized comparison against sorted() ----------

@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
def test_matches_builtin_sorted_on_seeded_random_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-50, 50) for _ in range(rng.randint(0, 120))]
    assert quicksort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [100, 101, 102])
def test_matches_builtin_sorted_on_large_seeded_lists(seed):
    rng = random.Random(seed)
    arr = [rng.randint(-10**6, 10**6) for _ in range(400)]
    assert quicksort(arr) == sorted(arr)


def test_does_not_mutate_random_input():
    rng = random.Random(2024)
    arr = [rng.randint(0, 9) for _ in range(60)]
    snapshot = list(arr)
    quicksort(arr)
    assert arr == snapshot
