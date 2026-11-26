import itertools
from math import comb

import pytest

from powerset import powerset


def _as_set_of_tuples(subsets):
    """Convert a list of list-subsets into a set of tuples for order-free comparison."""
    return {tuple(subset) for subset in subsets}


def _reference_subsets(arr):
    """Every subset of arr as a tuple, computed independently with itertools."""
    return {
        tuple(combo)
        for size in range(len(arr) + 1)
        for combo in itertools.combinations(arr, size)
    }


def _reference_order(arr):
    """Independent iterative construction of the expected output order.

    Processing elements from last to first and appending [x] + s for each
    existing subset s reproduces the spec's ordering exactly.
    """
    result = [[]]
    for x in reversed(arr):
        result = result + [[x] + s for s in result]
    return result


# ---------------------------------------------------------------------------
# Exact-value tests
# ---------------------------------------------------------------------------

def test_empty_list_returns_only_empty_subset():
    assert powerset([]) == [[]]


def test_single_element_list():
    assert powerset(['a']) == [[], ['a']]


def test_two_element_list_exact_order():
    assert powerset(['a', 'b']) == [[], ['b'], ['a'], ['a', 'b']]


def test_three_element_list_matches_spec_example_exactly():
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


def test_zero_is_treated_as_a_normal_element():
    assert powerset([0]) == [[], [0]]


def test_none_as_an_element_is_a_normal_element():
    assert powerset([None, 0]) == [[], [0], [None], [None, 0]]


def test_mixed_types_exact():
    assert powerset([1, 'a']) == [[], ['a'], [1], [1, 'a']]


def test_tuple_elements_are_treated_as_opaque_items():
    assert powerset([(1, 2), (3,)]) == [[], [(3,)], [(1, 2)], [(1, 2), (3,)]]


@pytest.mark.parametrize("n", range(0, 7))
def test_exact_order_matches_independent_construction(n):
    arr = list(range(1, n + 1))
    assert powerset(arr) == _reference_order(arr)


def test_four_element_exact_value():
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
# Structural properties
# ---------------------------------------------------------------------------

def test_result_is_a_list_of_lists():
    result = powerset(['x', 'y', 'z'])
    assert isinstance(result, list)
    for subset in result:
        assert isinstance(subset, list)


@pytest.mark.parametrize("n", range(0, 11))
def test_number_of_subsets_is_two_to_the_n(n):
    arr = list(range(n))
    assert len(powerset(arr)) == 2 ** n


@pytest.mark.parametrize("n", range(0, 6))
def test_subset_sizes_match_binomial_coefficients(n):
    arr = list(range(n))
    result = powerset(arr)
    for size in range(n + 1):
        count = sum(1 for s in result if len(s) == size)
        assert count == comb(n, size)


def test_empty_set_appears_exactly_once():
    result = powerset(['a', 'b', 'c', 'd'])
    assert result.count([]) == 1


def test_full_set_appears_exactly_once():
    arr = ['a', 'b', 'c', 'd']
    result = powerset(arr)
    assert result.count(arr) == 1


@pytest.mark.parametrize(
    "arr",
    [
        [],
        ['a'],
        ['a', 'b'],
        ['a', 'b', 'c'],
        [1, 2, 3, 4],
        ['x', 1, None, (2, 3)],
        list(range(8)),
    ],
    ids=["empty", "one", "two", "three", "ints4", "mixed", "range8"],
)
def test_contains_every_subset_exactly_as_a_set(arr):
    result = powerset(arr)
    expected = _reference_subsets(arr)
    assert _as_set_of_tuples(result) == expected
    assert len(result) == len(expected)


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 10])
def test_no_duplicate_subsets(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len({tuple(s) for s in result}) == len(result)


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8])
def test_every_subset_only_contains_input_elements(n):
    arr = [f"e{i}" for i in range(n)]
    for subset in powerset(arr):
        for item in subset:
            assert item in arr


@pytest.mark.parametrize("n", [2, 3, 5, 8])
def test_elements_within_each_subset_keep_input_order(n):
    arr = [f"e{i}" for i in range(n)]
    for subset in powerset(arr):
        indices = [arr.index(item) for item in subset]
        assert indices == sorted(indices)


def test_subsets_do_not_share_mutable_state():
    first = powerset(['a'])
    first[1].append('mutated')
    second = powerset(['a'])
    assert second == [[], ['a']]


def test_input_list_is_not_mutated():
    arr = ['a', 'b', 'c']
    snapshot = list(arr)
    powerset(arr)
    assert arr == snapshot


def test_repeated_calls_give_equal_results():
    arr = ['p', 'q', 'r', 's']
    assert powerset(arr) == powerset(arr)
