import pytest
from powerset import powerset


def expected_by_bitmask(arr):
    n = len(arr)
    result = []
    for i in range(2 ** n):
        result.append([arr[j] for j in range(n) if (i >> (n - 1 - j)) & 1])
    return result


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
def test_length_is_power_of_two(n):
    assert len(powerset(list(range(n)))) == 2 ** n


@pytest.mark.parametrize("n", range(0, 8))
def test_matches_bitmask_oracle(n):
    arr = list(range(10, 10 + n))
    assert powerset(arr) == expected_by_bitmask(arr)


@pytest.mark.parametrize("n", range(0, 8))
def test_all_subsets_unique(n):
    result = powerset(list(range(n)))
    keys = [tuple(s) for s in result]
    assert len(set(keys)) == len(keys)


def test_contains_empty_and_full():
    arr = [5, 6, 7, 8]
    result = powerset(arr)
    assert [] in result
    assert arr in result


def test_subsets_preserve_order():
    arr = [3, 1, 2]
    for s in powerset(arr):
        idx = [arr.index(x) for x in s]
        assert idx == sorted(idx)


def test_input_not_mutated():
    arr = [1, 2, 3]
    powerset(arr)
    assert arr == [1, 2, 3]


def test_result_lists_are_independent():
    result = powerset([1, 2])
    result[1].append(99)
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]
    assert result[0] == []


def test_inner_lists_are_lists():
    for s in powerset([1, 2, 3]):
        assert isinstance(s, list)


def test_non_numeric_elements():
    assert powerset(['x', None]) == [[], [None], ['x'], ['x', None]]


def test_falsy_elements():
    assert powerset([0, '']) == [[], [''], [0], [0, '']]


def test_nested_list_elements():
    assert powerset([[1], [2]]) == [[], [[2]], [[1]], [[1], [2]]]
