import itertools
import random

import pytest

from powerset import powerset


def _as_tuples(subsets):
    return [tuple(s) for s in subsets]


def _expected_tuples(arr):
    return [
        tuple(c)
        for k in range(len(arr) + 1)
        for c in itertools.combinations(arr, k)
    ]


# --- Exact expected values -------------------------------------------------

def test_example_from_spec_exact_output():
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


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], [[]]),
        ([1], [[], [1]]),
        (['x'], [[], ['x']]),
        ([None], [[], [None]]),
        ([1, 2], [[], [2], [1], [1, 2]]),
        ([0, ''], [[], [''], [0], [0, '']]),
        ([[1], [2]], [[], [[2]], [[1]], [[1], [2]]]),
    ],
)
def test_exact_small_outputs(arr, expected):
    assert powerset(arr) == expected


# --- Empty and single-element boundaries -----------------------------------

def test_empty_input_returns_exactly_one_empty_subset():
    result = powerset([])
    assert result == [[]]
    assert len(result) == 1
    assert result[0] == []
    assert type(result[0]) is list


def test_single_element_returns_empty_and_singleton():
    result = powerset([42])
    assert len(result) == 2
    assert [] in result
    assert [42] in result


def test_result_always_contains_empty_set_and_full_set():
    arr = [5, 6, 7, 8]
    result = powerset(arr)
    assert [] in result
    assert list(arr) in result


# --- Structural properties over sizes --------------------------------------

@pytest.mark.parametrize("n", range(0, 9))
def test_length_is_two_to_the_n(n):
    arr = list(range(10, 10 + n))
    assert len(powerset(arr)) == 2 ** n


@pytest.mark.parametrize("n", range(0, 7))
def test_matches_all_combinations_exactly(n):
    arr = [f"e{i}" for i in range(n)]
    result = powerset(arr)
    assert sorted(_as_tuples(result)) == sorted(_expected_tuples(arr))


@pytest.mark.parametrize("n", range(0, 7))
def test_all_subsets_are_distinct(n):
    arr = list(range(n))
    result = _as_tuples(powerset(arr))
    assert len(set(result)) == 2 ** n


@pytest.mark.parametrize("n", range(1, 9))
def test_each_subset_is_a_list(n):
    result = powerset(list(range(n)))
    assert all(type(s) is list for s in result)


@pytest.mark.parametrize("n", range(1, 9))
def test_total_element_count_is_n_times_two_to_the_n_minus_one(n):
    # Each element appears in exactly half of all subsets.
    result = powerset(list(range(n)))
    assert sum(len(s) for s in result) == n * 2 ** (n - 1)


@pytest.mark.parametrize("n", range(1, 7))
def test_each_element_appears_in_exactly_half_of_subsets(n):
    arr = list(range(n))
    result = powerset(arr)
    for x in arr:
        assert sum(1 for s in result if x in s) == 2 ** (n - 1)


@pytest.mark.parametrize("n", range(0, 7))
def test_subsets_preserve_relative_order_of_input(n):
    arr = [f"v{i}" for i in range(n)]
    for s in powerset(arr):
        assert s == [x for x in arr if x in s]


# --- Element-value edge cases ----------------------------------------------

def test_falsy_elements_are_not_dropped():
    arr = [0, '', None, ()]
    result = powerset(arr)
    assert len(result) == 16
    assert [0] in result
    assert [''] in result
    assert [None] in result
    assert [()] in result
    assert [0, '', None, ()] in result


def test_mixed_element_types_are_handled():
    arr = [1, '1', (1,), None, 2.5]
    result = powerset(arr)
    assert len(result) == 32
    assert len(set(_as_tuples(result))) == 32
    assert ['1', 2.5] in result
    assert [(1,), None] in result


def test_negative_and_large_integers():
    arr = [-1, 10**18, -10**18]
    result = powerset(arr)
    assert len(result) == 8
    assert [-1, 10**18, -10**18] in result
    assert [10**18] in result


# --- Input handling and determinism ----------------------------------------

def test_input_list_is_not_mutated():
    arr = [1, 2, 3, 4]
    snapshot = list(arr)
    powerset(arr)
    assert arr == snapshot


def test_repeated_calls_are_deterministic():
    arr = ['p', 'q', 'r', 's']
    assert powerset(arr) == powerset(arr)


def test_returned_list_is_a_new_object_each_call():
    arr = [1, 2]
    first = powerset(arr)
    second = powerset(arr)
    assert first is not second
    first.append(['junk'])
    assert ['junk'] not in second
    assert len(powerset(arr)) == 4


# --- Seeded randomized property checks -------------------------------------

def test_seeded_random_arrays_match_combinations():
    rng = random.Random(20240601)
    for _ in range(25):
        n = rng.randint(0, 8)
        arr = rng.sample(range(1000), n)
        result = powerset(arr)
        assert len(result) == 2 ** n
        assert sorted(_as_tuples(result)) == sorted(_expected_tuples(arr))


# --- Moderate size boundary -------------------------------------------------

def test_twelve_elements_full_structure():
    arr = list(range(12))
    result = powerset(arr)
    assert len(result) == 4096
    assert result[0] == []
    assert result[-1] == arr
    assert len(set(_as_tuples(result))) == 4096
