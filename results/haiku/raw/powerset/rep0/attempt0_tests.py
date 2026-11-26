import itertools

import pytest

from powerset import powerset


def _combos_as_tuples(items):
    """Reference oracle: every subset of items as a tuple, via itertools."""
    return [
        tuple(c)
        for r in range(len(items) + 1)
        for c in itertools.combinations(items, r)
    ]


def _is_subsequence(sub, seq):
    it = iter(seq)
    return all(x in it for x in sub)


# ---------- exact-value tests ----------

def test_empty_input_returns_single_empty_subset():
    assert powerset([]) == [[]]


def test_single_element_input():
    assert powerset(['a']) == [[], ['a']]


def test_two_elements_exact_order():
    assert powerset(['x', 'y']) == [[], ['y'], ['x'], ['x', 'y']]


def test_three_elements_matches_spec_example_exactly():
    assert powerset(['a', 'b', 'c']) == [
        [], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c'],
    ]


def test_four_elements_exact_order():
    assert powerset(['a', 'b', 'c', 'd']) == [
        [], ['d'], ['c'], ['c', 'd'], ['b'], ['b', 'd'], ['b', 'c'], ['b', 'c', 'd'],
        ['a'], ['a', 'd'], ['a', 'c'], ['a', 'c', 'd'],
        ['a', 'b'], ['a', 'b', 'd'], ['a', 'b', 'c'], ['a', 'b', 'c', 'd'],
    ]


def test_mixed_types_exact_order():
    assert powerset([1, 'a', None]) == [
        [], [None], ['a'], ['a', None], [1], [1, None], [1, 'a'], [1, 'a', None],
    ]


def test_single_integer_element():
    assert powerset([42]) == [[], [42]]


# ---------- structural / property tests ----------

@pytest.mark.parametrize("n", list(range(0, 9)))
def test_count_is_two_to_the_n(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len(result) == 2 ** n


@pytest.mark.parametrize("n", list(range(0, 9)))
def test_no_duplicate_subsets(n):
    arr = list(range(n))
    result = powerset(arr)
    as_tuples = [tuple(s) for s in result]
    assert len(set(as_tuples)) == 2 ** n


@pytest.mark.parametrize("n", list(range(0, 9)))
def test_matches_itertools_reference_as_set(n):
    arr = [chr(ord('a') + i) for i in range(n)]
    result = powerset(arr)
    assert sorted(tuple(s) for s in result) == sorted(_combos_as_tuples(arr))


@pytest.mark.parametrize("arr", [
    [],
    ['a'],
    ['a', 'b'],
    ['a', 'b', 'c'],
    [3, 1, 2],
    ['z', 'y', 'x', 'w'],
])
def test_empty_set_always_present(arr):
    assert [] in powerset(arr)


@pytest.mark.parametrize("arr", [
    [],
    ['a'],
    ['a', 'b'],
    ['a', 'b', 'c'],
    [3, 1, 2],
    ['z', 'y', 'x', 'w'],
])
def test_full_set_always_present(arr):
    assert list(arr) in powerset(arr)


@pytest.mark.parametrize("arr", [
    ['a', 'b', 'c'],
    ['a', 'b', 'c', 'd', 'e'],
    [5, 3, 9, 1],
])
def test_every_subset_is_a_subsequence_of_input(arr):
    for subset in powerset(arr):
        assert _is_subsequence(subset, arr), f"{subset} not in input order of {arr}"


@pytest.mark.parametrize("arr", [
    ['a', 'b', 'c'],
    ['a', 'b', 'c', 'd'],
    [5, 3, 9, 1],
])
def test_every_element_drawn_from_input(arr):
    allowed = set(arr)
    for subset in powerset(arr):
        assert set(subset) <= allowed


@pytest.mark.parametrize("arr", [
    ['a', 'b', 'c'],
    ['a', 'b', 'c', 'd'],
])
def test_subsets_have_no_repeated_elements(arr):
    for subset in powerset(arr):
        assert len(subset) == len(set(subset))


def test_every_subset_is_a_list():
    for subset in powerset(['a', 'b', 'c']):
        assert isinstance(subset, list)


def test_result_is_a_list():
    assert isinstance(powerset(['a', 'b']), list)


def test_subset_sizes_follow_binomial_distribution():
    arr = ['a', 'b', 'c', 'd']
    sizes = sorted(len(s) for s in powerset(arr))
    expected = sorted(
        len(c) for r in range(len(arr) + 1) for c in itertools.combinations(arr, r)
    )
    assert sizes == expected
    assert sizes.count(0) == 1
    assert sizes.count(2) == 6


# ---------- input handling ----------

def test_input_list_is_not_mutated():
    arr = ['a', 'b', 'c', 'd']
    snapshot = list(arr)
    powerset(arr)
    assert arr == snapshot


def test_full_subset_is_not_the_input_object():
    arr = ['a', 'b', 'c']
    result = powerset(arr)
    full = result[-1]
    assert full == arr
    assert full is not arr


def test_repeated_calls_are_independent():
    first = powerset(['a', 'b'])
    first.append(['sentinel'])
    second = powerset(['a', 'b'])
    assert second == [[], ['b'], ['a'], ['a', 'b']]


def test_tuple_input_produces_list_of_lists():
    result = powerset(('a', 'b'))
    assert result == [[], ['b'], ['a'], ['a', 'b']]
    assert all(isinstance(s, list) for s in result)


# ---------- boundary / performance ----------

def test_ten_elements_is_fast_and_correct_count():
    arr = list(range(10))
    result = powerset(arr)
    assert len(result) == 1024
    assert result[0] == []
    assert result[-1] == arr


# ---------- error conditions ----------

def test_non_iterable_integer_raises_type_error():
    with pytest.raises(TypeError):
        powerset(5)
