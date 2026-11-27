import itertools
import math

import pytest

from subsequences import subsequences


def oracle(a, b, k):
    """Reference: all strictly increasing k-element lists from range(a, b)."""
    return [list(c) for c in itertools.combinations(range(a, b), k)]


# --- Spec example and hand-computed values ---

def test_spec_example():
    assert subsequences(a=1, b=5, k=3) == [
        [1, 2, 3],
        [1, 2, 4],
        [1, 3, 4],
        [2, 3, 4],
    ]


def test_k_one_returns_each_element_as_singleton():
    assert subsequences(0, 3, 1) == [[0], [1], [2]]


def test_pairs_from_zero_to_four():
    assert subsequences(0, 4, 2) == [
        [0, 1],
        [0, 2],
        [0, 3],
        [1, 2],
        [1, 3],
        [2, 3],
    ]


def test_exact_fit_single_result():
    assert subsequences(0, 3, 3) == [[0, 1, 2]]


def test_k_equals_range_length_plus_one_is_empty():
    assert subsequences(0, 2, 3) == []


def test_k_larger_than_range_is_empty():
    assert subsequences(0, 1, 5) == []


def test_negative_start_values():
    assert subsequences(-2, 1, 2) == [[-2, -1], [-2, 0], [-1, 0]]


def test_nonzero_offset_start():
    assert subsequences(100, 103, 2) == [[100, 101], [100, 102], [101, 102]]


def test_single_element_range_k_one():
    assert subsequences(7, 8, 1) == [[7]]


# --- Empty-result edge cases ---

@pytest.mark.parametrize("a,b,k", [
    (3, 3, 1),    # empty range, k=1
    (3, 3, 2),    # empty range, k=2
    (5, 2, 1),    # reversed bounds
    (5, 2, 3),    # reversed bounds, larger k
    (0, 2, 3),    # range too short by one
    (0, 1, 2),    # range too short
    (10, 10, 5),  # empty range
])
def test_empty_results(a, b, k):
    assert subsequences(a, b, k) == []


# --- k == 0 behaviour ---

@pytest.mark.parametrize("a,b", [(0, 0), (0, 5), (5, 0), (-3, 3), (4, 2)])
def test_k_zero_returns_single_empty_sequence(a, b):
    assert subsequences(a, b, 0) == [[]]


# --- Boundary: b = a + k exactly ---

@pytest.mark.parametrize("a,k", [(0, 1), (0, 2), (0, 3), (-4, 4), (9, 5)])
def test_exact_fit_has_one_sequence(a, k):
    b = a + k
    assert subsequences(a, b, k) == [list(range(a, b))]


# --- Count checks: result length equals C(n, k) ---

@pytest.mark.parametrize("n", range(0, 9))
@pytest.mark.parametrize("k", range(1, 9))
def test_count_matches_binomial(n, k):
    a = 0
    b = a + n
    result = subsequences(a, b, k)
    assert len(result) == math.comb(n, k)


# --- Oracle comparison: exact values and ordering ---

@pytest.mark.parametrize("a,b,k", [
    (0, 1, 1),
    (0, 5, 1),
    (0, 5, 2),
    (0, 5, 3),
    (0, 5, 4),
    (0, 5, 5),
    (1, 5, 3),
    (-3, 4, 2),
    (-3, 4, 3),
    (10, 16, 4),
    (0, 12, 6),
    (-5, 5, 5),
    (2, 20, 3),
])
def test_matches_itertools_combinations(a, b, k):
    assert subsequences(a, b, k) == oracle(a, b, k)


# --- Structural properties of the output ---

@pytest.mark.parametrize("a,b,k", [(0, 8, 3), (-4, 6, 4), (1, 12, 5)])
def test_each_sequence_has_length_k(a, b, k):
    for seq in subsequences(a, b, k):
        assert len(seq) == k


@pytest.mark.parametrize("a,b,k", [(0, 8, 3), (-4, 6, 4), (1, 12, 5)])
def test_each_sequence_strictly_ascending(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))


@pytest.mark.parametrize("a,b,k", [(0, 8, 3), (-4, 6, 4), (1, 12, 5)])
def test_all_elements_within_half_open_range(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(a <= x < b for x in seq)


@pytest.mark.parametrize("a,b,k", [(0, 8, 3), (-4, 6, 4), (1, 12, 5)])
def test_no_duplicate_sequences(a, b, k):
    result = subsequences(a, b, k)
    assert len(result) == len({tuple(s) for s in result})


@pytest.mark.parametrize("a,b,k", [(0, 8, 3), (-4, 6, 4), (1, 12, 5)])
def test_output_is_lexicographically_sorted(a, b, k):
    result = subsequences(a, b, k)
    assert result == sorted(result)


def test_result_is_list_of_lists_not_tuples():
    result = subsequences(0, 4, 2)
    assert isinstance(result, list)
    assert all(type(seq) is list for seq in result)


def test_elements_are_ints():
    result = subsequences(-2, 3, 3)
    assert all(type(x) is int for seq in result for x in seq)


# --- Independence of returned objects / no shared state ---

def test_repeated_calls_return_equal_results():
    first = subsequences(0, 6, 3)
    second = subsequences(0, 6, 3)
    assert first == second


def test_mutating_result_does_not_affect_later_calls():
    first = subsequences(0, 5, 2)
    expected = oracle(0, 5, 2)
    first[0].append(999)
    first.append([-1, -1])
    second = subsequences(0, 5, 2)
    assert second == expected


def test_inner_lists_are_distinct_objects():
    result = subsequences(0, 5, 2)
    ids = {id(seq) for seq in result}
    assert len(ids) == len(result)


def test_calls_with_different_args_do_not_interfere():
    subsequences(0, 10, 4)
    assert subsequences(0, 3, 2) == [[0, 1], [0, 2], [1, 2]]


# --- Stress / depth: still fast and correct ---

def test_large_k_equal_to_range_length_recursion_depth():
    k = 200
    assert subsequences(0, k, k) == [list(range(k))]


def test_many_singletons():
    assert subsequences(0, 300, 1) == [[i] for i in range(300)]


def test_moderate_combinations_count_and_first_last():
    result = subsequences(0, 20, 3)
    assert len(result) == math.comb(20, 3)
    assert result[0] == [0, 1, 2]
    assert result[-1] == [17, 18, 19]
