import itertools

import pytest

from powerset import powerset


def _is_subsequence(sub, seq):
    it = iter(seq)
    return all(any(x is y or x == y for y in it) for x in sub)


def _expected_sets(arr):
    return {
        frozenset(c)
        for r in range(len(arr) + 1)
        for c in itertools.combinations(arr, r)
    }


# --- exact outputs -------------------------------------------------------

def test_spec_example_exact_order():
    assert powerset(['a', 'b', 'c']) == [
        [], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c'],
    ]


def test_empty_input_returns_single_empty_subset():
    assert powerset([]) == [[]]


def test_single_element():
    assert powerset(['x']) == [[], ['x']]


def test_two_elements_exact():
    assert powerset(['a', 'b']) == [[], ['b'], ['a'], ['a', 'b']]


def test_three_integers_exact():
    assert powerset([1, 2, 3]) == [
        [], [3], [2], [2, 3], [1], [1, 3], [1, 2], [1, 2, 3],
    ]


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([0], [[], [0]]),
        ([None], [[], [None]]),
        (["", "x"], [[], ["x"], [""], ["", "x"]]),
        ([(1, 2)], [[], [(1, 2)]]),
        ([[1], [2]], [[], [[2]], [[1]], [[1], [2]]]),
    ],
)
def test_various_element_types_exact(arr, expected):
    assert powerset(arr) == expected


# --- structural properties -----------------------------------------------

@pytest.mark.parametrize("n", range(0, 13))
def test_count_is_two_to_the_n(n):
    arr = list(range(n))
    assert len(powerset(arr)) == 2 ** n


@pytest.mark.parametrize("n", range(0, 11))
def test_matches_reference_set_of_subsets(n):
    arr = [f"e{i}" for i in range(n)]
    result = powerset(arr)
    assert {frozenset(s) for s in result} == _expected_sets(arr)


@pytest.mark.parametrize("n", range(0, 11))
def test_all_subsets_are_distinct(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len({frozenset(s) for s in result}) == len(result)


@pytest.mark.parametrize("n", range(0, 11))
def test_each_subset_keeps_input_order(n):
    arr = list(range(n))
    for s in powerset(arr):
        assert _is_subsequence(s, arr)
        assert s == sorted(s)


def test_empty_set_is_present_exactly_once():
    result = powerset(['a', 'b', 'c', 'd'])
    assert [] in result
    assert result.count([]) == 1


def test_full_set_is_present_exactly_once():
    arr = ['a', 'b', 'c', 'd']
    result = powerset(arr)
    assert result.count(arr) == 1


def test_every_element_is_a_subset_of_input():
    arr = [1, 2, 3, 4, 5]
    for s in powerset(arr):
        assert all(x in arr for x in s)


def test_every_subset_is_a_list():
    for s in powerset([1, 2, 3]):
        assert type(s) is list


def test_subset_sizes_follow_binomial_distribution():
    n = 6
    arr = list(range(n))
    sizes = sorted(len(s) for s in powerset(arr))
    expected = sorted(
        r for r in range(n + 1) for _ in itertools.combinations(arr, r)
    )
    assert sizes == expected


def test_each_subset_contains_no_duplicates():
    for s in powerset(['a', 'b', 'c', 'd']):
        assert len(s) == len(set(s))


def test_inner_lists_are_distinct_objects():
    result = powerset(list(range(6)))
    assert len({id(s) for s in result}) == len(result)


def test_identity_of_elements_is_preserved():
    sentinel = object()
    result = powerset([sentinel])
    assert result[1][0] is sentinel


# --- side effects / independence -----------------------------------------

def test_input_list_is_not_mutated():
    arr = ['a', 'b', 'c']
    original = list(arr)
    powerset(arr)
    assert arr == original


def test_each_call_returns_fresh_result():
    first = powerset(['a', 'b'])
    first.append(['junk'])
    first[1].append('z')
    second = powerset(['a', 'b'])
    assert second == [[], ['b'], ['a'], ['a', 'b']]


def test_mutating_one_subset_does_not_affect_others():
    result = powerset(['a', 'b', 'c'])
    result[1].append('zzz')
    assert result[0] == []
    assert result[2] == ['b']


def test_repeated_calls_are_deterministic():
    arr = ['p', 'q', 'r', 's']
    assert powerset(arr) == powerset(arr)


# --- boundary values ------------------------------------------------------

@pytest.mark.parametrize("n", [14, 15])
def test_larger_input_count_and_membership(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len(result) == 2 ** n
    assert [] in result
    assert arr in result
    assert result.count([]) == 1
    assert result.count(arr) == 1
