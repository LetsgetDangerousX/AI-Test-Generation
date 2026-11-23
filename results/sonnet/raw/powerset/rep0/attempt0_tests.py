import pytest
from powerset import powerset


def test_empty():
    assert powerset([]) == [[]]


def test_single():
    assert powerset(['a']) == [[], ['a']]


def test_two():
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]


def test_spec_example_exact():
    assert powerset(['a', 'b', 'c']) == [
        [], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c']
    ]


@pytest.mark.parametrize("n", range(0, 8))
def test_count(n):
    assert len(powerset(list(range(n)))) == 2 ** n


@pytest.mark.parametrize("n", range(0, 7))
def test_all_unique_subsets(n):
    res = powerset(list(range(n)))
    keys = [tuple(s) for s in res]
    assert len(set(keys)) == len(keys)


@pytest.mark.parametrize("n", range(0, 7))
def test_subsets_preserve_order_and_membership(n):
    arr = list(range(n))
    for s in powerset(arr):
        assert s == sorted(s)
        assert all(x in arr for x in s)


def test_contains_empty_and_full():
    arr = [5, 6, 7, 8]
    res = powerset(arr)
    assert [] in res
    assert arr in res


def test_sizes_distribution():
    res = powerset([1, 2, 3, 4])
    sizes = [len(s) for s in res]
    assert [sizes.count(k) for k in range(5)] == [1, 4, 6, 4, 1]


def test_input_not_mutated():
    arr = [1, 2, 3]
    powerset(arr)
    assert arr == [1, 2, 3]


def test_returns_lists():
    res = powerset([1, 2, 3])
    assert isinstance(res, list)
    assert all(isinstance(s, list) for s in res)


def test_non_aliasing_subsets():
    res = powerset([1, 2])
    res[1].append(99)
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]
    assert res[0] == []


def test_mixed_types():
    assert powerset([None, 'x']) == [[], ['x'], [None], [None, 'x']]


def test_tuple_input():
    assert powerset((1, 2)) == [[], [2], [1], [1, 2]]


def test_four_exact():
    assert powerset([1, 2, 3, 4]) == [
        [], [4], [3], [3, 4], [2], [2, 4], [2, 3], [2, 3, 4],
        [1], [1, 4], [1, 3], [1, 3, 4], [1, 2], [1, 2, 4], [1, 2, 3], [1, 2, 3, 4],
    ]
