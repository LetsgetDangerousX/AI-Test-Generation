import pytest
from powerset import powerset


def test_empty():
    assert powerset([]) == [[]]


def test_single():
    assert powerset([1]) == [[], [1]]


def test_two():
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]


def test_spec_example():
    assert powerset(['a', 'b', 'c']) == [
        [], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c']
    ]


def test_four_elements_exact():
    assert powerset([1, 2, 3, 4]) == [
        [], [4], [3], [3, 4], [2], [2, 4], [2, 3], [2, 3, 4],
        [1], [1, 4], [1, 3], [1, 3, 4], [1, 2], [1, 2, 4], [1, 2, 3], [1, 2, 3, 4],
    ]


@pytest.mark.parametrize("n", range(0, 9))
def test_size_and_uniqueness(n):
    arr = list(range(n))
    result = powerset(arr)
    assert len(result) == 2 ** n
    assert len({tuple(s) for s in result}) == 2 ** n
    assert [] in result
    assert arr in result


@pytest.mark.parametrize("n", range(0, 8))
def test_subsets_preserve_order_and_membership(n):
    arr = list(range(n))
    for s in powerset(arr):
        assert s == sorted(s)
        assert set(s) <= set(arr)


def test_input_not_mutated():
    arr = [1, 2, 3]
    powerset(arr)
    assert arr == [1, 2, 3]


def test_subsets_are_independent_lists():
    result = powerset([1, 2, 3])
    result[1].append(99)
    assert result[0] == []
    fresh = powerset([1, 2, 3])
    assert fresh[1] == [3]


def test_mixed_types():
    assert powerset(['x', 5, None]) == [
        [], [None], [5], [5, None], ['x'], ['x', None], ['x', 5], ['x', 5, None]
    ]


def test_nested_list_elements():
    assert powerset([[1], [2]]) == [[], [[2]], [[1]], [[1], [2]]]


def test_repeated_calls_consistent():
    assert powerset([1, 2]) == powerset([1, 2])
