import itertools
from collections import Counter
from math import comb

import pytest

from powerset import powerset


def _index_tuple(arr, subset):
    """Map a subset (list of elements) to a tuple of their positions in arr."""
    return tuple(arr.index(x) for x in subset)


def _canonical_from_result(arr, subsets):
    return sorted(_index_tuple(arr, s) for s in subsets)


def _canonical_expected(arr):
    n = len(arr)
    return sorted(
        tuple(combo)
        for r in range(n + 1)
        for combo in itertools.combinations(range(n), r)
    )


# ---------------------------------------------------------------------------
# Exact-value tests (normal cases, including the spec example)
# ---------------------------------------------------------------------------

def test_spec_example_exact_output_and_order():
    assert powerset(['a', 'b', 'c']) == [
        [],
        ['c'],
        ['b'],
        ['b', 'c'],
        ['a'],
        ['a', 'c'],
        ['a', 'b'],
        ['a', 'b', 'c'],
    ]


def test_empty_input_returns_only_empty_subset():
    assert powerset([]) == [[]]


def test_single_element_returns_empty_and_full():
    assert powerset(['x']) == [[], ['x']]


def test_two_elements_exact():
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]


def test_three_integers_exact():
    assert powerset([1, 2, 3]) == [
        [],
        [3],
        [2],
        [2, 3],
        [1],
        [1, 3],
        [1, 2],
        [1, 2, 3],
    ]


def test_falsy_elements_are_kept():
    assert powerset([0, None, '']) == [
        [],
        [''],
        [None],
        [None, ''],
        [0],
        [0, ''],
        [0, None],
        [0, None, ''],
    ]


def test_unhashable_elements_are_supported():
    assert powerset([[1], [2]]) == [[], [[2]], [[1]], [[1], [2]]]


def test_negative_and_mixed_type_elements():
    assert powerset([-1, 'a']) == [[], ['a'], [-1], [-1, 'a']]


# ---------------------------------------------------------------------------
# Size and count properties
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 6, 7, 8, 10])
def test_number_of_subsets_is_two_to_the_n(n):
    arr = list(range(n))
    assert len(powerset(arr)) == 2 ** n


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10])
def test_total_element_count_is_n_times_two_to_the_n_minus_one(n):
    arr = list(range(n))
    result = powerset(arr)
    total = sum(len(s) for s in result)
    assert total == n * 2 ** (n - 1)


@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 8])
def test_number_of_subsets_of_each_size_is_binomial(n):
    arr = list(range(n))
    result = powerset(arr)
    counts = Counter(len(s) for s in result)
    expected = {k: comb(n, k) for k in range(n + 1)}
    assert dict(counts) == expected


# ---------------------------------------------------------------------------
# Correctness against an independent oracle
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [
        [],
        ['a'],
        ['a', 'b'],
        ['a', 'b', 'c'],
        [1, 2, 3, 4],
        ['p', 'q', 'r', 's', 't'],
        [10, 'x', None, 3.5, (1, 2)],
        list(range(6)),
    ],
    ids=lambda a: repr(a)[:30],
)
def test_matches_itertools_oracle_as_set_of_subsets(arr):
    result = powerset(arr)
    assert _canonical_from_result(arr, result) == _canonical_expected(arr)


@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 6])
def test_every_subset_is_a_combination_of_arr_in_arr_order(n):
    arr = [f"e{i}" for i in range(n)]
    for subset in powerset(arr):
        indices = [arr.index(x) for x in subset]
        assert indices == sorted(indices)
        assert len(set(indices)) == len(indices)


# ---------------------------------------------------------------------------
# Required members: empty set and arr itself
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "arr",
    [[], [1], [1, 2], ['a', 'b', 'c'], [None, 0, ''], [[1], [2], [3]]],
    ids=lambda a: repr(a)[:30],
)
def test_result_contains_empty_set_and_arr_itself(arr):
    result = powerset(arr)
    assert [] in result
    assert arr in result


def test_first_element_is_empty_subset():
    assert powerset([5, 6, 7])[0] == []


def test_last_element_is_full_arr():
    arr = [5, 6, 7]
    assert powerset(arr)[-1] == [5, 6, 7]


# ---------------------------------------------------------------------------
# Distinctness and structure
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_all_subsets_are_distinct(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len({tuple(s) for s in result}) == len(result)


def test_result_is_a_list_of_lists():
    result = powerset(['a', 'b'])
    assert isinstance(result, list)
    assert all(isinstance(s, list) for s in result)


def test_each_returned_subset_is_a_distinct_object():
    result = powerset([1, 2, 3, 4])
    assert len({id(s) for s in result}) == len(result)


def test_subset_elements_are_the_same_objects_as_in_arr():
    obj_a, obj_b = object(), object()
    arr = [obj_a, obj_b]
    result = powerset(arr)
    for subset in result:
        for item in subset:
            assert any(item is original for original in arr)


def test_recursive_structure_for_four_elements_exact():
    assert powerset([1, 2, 3, 4]) == [
        [],
        [4],
        [3],
        [3, 4],
        [2],
        [2, 4],
        [2, 3],
        [2, 3, 4],
        [1],
        [1, 4],
        [1, 3],
        [1, 3, 4],
        [1, 2],
        [1, 2, 4],
        [1, 2, 3],
        [1, 2, 3, 4],
    ]


# ---------------------------------------------------------------------------
# Side-effect and state tests
# ---------------------------------------------------------------------------

def test_input_list_is_not_mutated():
    arr = [1, 2, 3, 4]
    snapshot = list(arr)
    powerset(arr)
    assert arr == snapshot


def test_input_list_identity_unchanged():
    arr = ['a', 'b', 'c']
    original_id = id(arr)
    powerset(arr)
    assert id(arr) == original_id
    assert arr == ['a', 'b', 'c']


def test_repeated_calls_return_equal_results():
    arr = ['a', 'b', 'c']
    first = powerset(arr)
    second = powerset(arr)
    assert first == second


def test_calls_on_different_inputs_do_not_interfere():
    a = powerset([1, 2])
    b = powerset([3])
    c = powerset([1, 2])
    assert a == [[], [2], [1], [1, 2]]
    assert b == [[], [3]]
    assert c == a


def test_mutating_result_does_not_affect_later_calls():
    result = powerset([1, 2])
    result[1].append(99)
    result.append(['junk'])
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]


def test_arr_elements_not_modified_by_call():
    arr = [[1], [2, 3]]
    powerset(arr)
    assert arr == [[1], [2, 3]]
    assert arr[0] == [1]
    assert arr[1] == [2, 3]
