from itertools import combinations

import pytest

from subsequences import subsequences


def test_spec_example():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_k_equals_one():
    assert subsequences(1, 5, 1) == [[1], [2], [3], [4]]


def test_k_equals_two():
    assert subsequences(0, 4, 2) == [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]


def test_k_equals_range_length():
    assert subsequences(1, 4, 3) == [[1, 2, 3]]


def test_k_larger_than_range_length():
    assert subsequences(1, 4, 4) == []
    assert subsequences(1, 4, 10) == []


def test_empty_range_equal_bounds():
    assert subsequences(3, 3, 1) == []
    assert subsequences(3, 3, 2) == []


def test_reversed_bounds():
    assert subsequences(5, 1, 1) == []
    assert subsequences(5, 1, 2) == []


def test_single_element_range_k1():
    assert subsequences(7, 8, 1) == [[7]]


def test_negative_start():
    assert subsequences(-2, 2, 2) == [
        [-2, -1], [-2, 0], [-2, 1], [-1, 0], [-1, 1], [0, 1]
    ]


def test_all_negative():
    assert subsequences(-5, -2, 2) == [[-5, -4], [-5, -3], [-4, -3]]


def test_k_zero():
    assert subsequences(1, 5, 0) == [[]]


def test_upper_bound_excluded():
    result = subsequences(0, 3, 1)
    assert [3] not in result
    assert result == [[0], [1], [2]]


def test_lower_bound_included():
    assert subsequences(10, 13, 2)[0] == [10, 11]


def test_last_element_present():
    assert subsequences(1, 6, 2)[-1] == [4, 5]


def test_count_and_strictly_ascending():
    res = subsequences(0, 7, 3)
    assert len(res) == 35
    for s in res:
        assert len(s) == 3
        assert all(x < y for x, y in zip(s, s[1:]))
        assert all(0 <= x < 7 for x in s)
    assert res == sorted(res)
    assert len({tuple(s) for s in res}) == 35


@pytest.mark.parametrize("a,b,k", [
    (0, 5, 1), (0, 5, 2), (0, 5, 3), (0, 5, 4), (0, 5, 5), (0, 5, 6),
    (2, 9, 3), (-3, 3, 4), (1, 2, 1), (4, 4, 1), (0, 8, 4), (-1, 1, 2),
])
def test_matches_itertools(a, b, k):
    expected = [list(c) for c in combinations(range(a, b), k)]
    assert subsequences(a, b, k) == expected


def test_returns_lists_of_lists():
    res = subsequences(0, 3, 2)
    assert isinstance(res, list)
    assert all(isinstance(s, list) for s in res)
    assert res == [[0, 1], [0, 2], [1, 2]]
