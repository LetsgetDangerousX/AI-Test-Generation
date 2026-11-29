import itertools

import pytest

from powerset import powerset


def expected_subset_tuples(items):
    """Reference set of all subsets of items, as tuples, built with itertools."""
    return {
        tuple(combo)
        for r in range(len(items) + 1)
        for combo in itertools.combinations(items, r)
    }


# --- Exact outputs -----------------------------------------------------------

def test_spec_example_exact_output():
    assert powerset(['a', 'b', 'c']) == [
        [], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c'],
    ]


def test_empty_input_returns_only_empty_subset():
    assert powerset([]) == [[]]


@pytest.mark.parametrize("value", ['x', 0, None, '', False, (1, 2)])
def test_single_element_returns_empty_and_singleton(value):
    assert powerset([value]) == [[], [value]]


def test_two_elements_exact_output():
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]


def test_three_integers_exact_output():
    assert powerset([1, 2, 3]) == [
        [], [3], [2], [2, 3], [1], [1, 3], [1, 2], [1, 2, 3],
    ]


def test_mixed_types_exact_output():
    assert powerset([1, 'a', None]) == [
        [], [None], ['a'], ['a', None], [1], [1, None], [1, 'a'], [1, 'a', None],
    ]


def test_list_elements_are_treated_as_plain_values():
    assert powerset([[1], [2]]) == [[], [[2]], [[1]], [[1], [2]]]


# --- Cardinality and uniqueness ----------------------------------------------

@pytest.mark.parametrize("n", range(0, 9))
def test_number_of_subsets_is_two_to_the_n(n):
    arr = list(range(n))
    assert len(powerset(arr)) == 2 ** n


@pytest.mark.parametrize("n", range(0, 7))
def test_all_subsets_are_distinct(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len({tuple(s) for s in result}) == 2 ** n


@pytest.mark.parametrize("n", range(0, 7))
def test_subsets_match_reference_set_exactly(n):
    arr = [f"e{i}" for i in range(n)]
    result = powerset(arr)
    assert {tuple(s) for s in result} == expected_subset_tuples(arr)


# --- Required members --------------------------------------------------------

@pytest.mark.parametrize("arr", [
    [],
    ['a'],
    ['a', 'b'],
    ['a', 'b', 'c'],
    [1, 2, 3, 4],
])
def test_empty_set_appears_exactly_once(arr):
    assert powerset(arr).count([]) == 1


@pytest.mark.parametrize("arr", [
    [],
    ['a'],
    ['a', 'b'],
    ['a', 'b', 'c'],
    [1, 2, 3, 4],
])
def test_full_set_appears_exactly_once(arr):
    assert powerset(arr).count(arr) == 1


# --- Structure of each subset -------------------------------------------------

def test_every_subset_is_a_list():
    result = powerset(['w', 'x', 'y', 'z'])
    assert all(type(s) is list for s in result)


def test_every_result_is_a_list_of_lists():
    result = powerset([1, 2, 3])
    assert type(result) is list


def test_elements_within_each_subset_keep_input_order():
    arr = ['a', 'b', 'c', 'd']
    for subset in powerset(arr):
        indices = [arr.index(x) for x in subset]
        assert indices == sorted(indices)
        assert len(set(indices)) == len(indices)


def test_subsets_contain_only_elements_from_input():
    arr = [10, 20, 30]
    for subset in powerset(arr):
        assert all(x in arr for x in subset)


# --- Input and output independence -------------------------------------------

def test_input_list_is_not_mutated():
    arr = [1, 2, 3]
    snapshot = list(arr)
    powerset(arr)
    assert arr == snapshot


def test_repeated_calls_are_deterministic():
    arr = ['p', 'q', 'r']
    assert powerset(arr) == powerset(arr)


def test_mutating_result_does_not_affect_later_calls():
    first = powerset([1])
    first[0].append('tampered')
    assert powerset([1]) == [[], [1]]


def test_mutating_input_after_call_does_not_change_result():
    arr = [1, 2]
    result = powerset(arr)
    arr[0] = 99
    assert result == [[], [2], [1], [1, 2]]


# --- Error conditions --------------------------------------------------------

@pytest.mark.parametrize("bad", [1, 2.5, object()])
def test_non_iterable_truthy_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        powerset(bad)


# --- Moderate size -----------------------------------------------------------

def test_ten_elements_produces_1024_correct_subsets():
    arr = list(range(10))
    result = powerset(arr)
    assert len(result) == 1024
    assert {tuple(s) for s in result} == expected_subset_tuples(arr)
