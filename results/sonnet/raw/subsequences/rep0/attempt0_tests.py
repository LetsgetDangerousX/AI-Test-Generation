from itertools import combinations

import pytest

from subsequences import subsequences


def expected(a, b, k):
    return [list(c) for c in combinations(range(a, b), k)]


def test_spec_example():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_k_one():
    assert subsequences(0, 3, 1) == [[0], [1], [2]]


def test_k_two():
    assert subsequences(1, 5, 2) == [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]


def test_k_equals_range_length():
    assert subsequences(1, 4, 3) == [[1, 2, 3]]


def test_k_one_less_than_range_length():
    assert subsequences(0, 4, 3) == [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]


def test_k_greater_than_range_length():
    assert subsequences(1, 4, 4) == []
    assert subsequences(0, 2, 5) == []


def test_empty_range_equal():
    assert subsequences(3, 3, 1) == []


def test_empty_range_reversed():
    assert subsequences(5, 2, 1) == []


def test_single_element_range():
    assert subsequences(7, 8, 1) == [[7]]


def test_k_zero_returns_single_empty():
    assert subsequences(1, 5, 0) == [[]]


def test_negative_start():
    assert subsequences(-2, 2, 2) == [
        [-2, -1], [-2, 0], [-2, 1], [-1, 0], [-1, 1], [0, 1]
    ]


def test_all_negative():
    assert subsequences(-5, -2, 2) == [[-5, -4], [-5, -3], [-4, -3]]


def test_upper_bound_excluded():
    result = subsequences(0, 5, 1)
    assert [5] not in result
    assert result == [[0], [1], [2], [3], [4]]


def test_lower_bound_included():
    assert subsequences(10, 13, 2)[0] == [10, 11]


@pytest.mark.parametrize("a,b,k", [
    (0, 5, 1), (0, 5, 2), (0, 5, 3), (0, 5, 4), (0, 5, 5),
    (0, 6, 3), (2, 9, 4), (-3, 4, 3), (0, 7, 2), (1, 8, 6),
    (0, 3, 3), (0, 3, 4), (4, 4, 2),
])
def test_matches_combinations(a, b, k):
    assert subsequences(a, b, k) == expected(a, b, k)


@pytest.mark.parametrize("n,k,count", [
    (5, 2, 10), (6, 3, 20), (7, 4, 35), (8, 1, 8), (4, 4, 1),
])
def test_counts(n, k, count):
    assert len(subsequences(0, n, k)) == count


def test_each_strictly_ascending_and_length_k():
    for s in subsequences(0, 7, 3):
        assert len(s) == 3
        assert all(x < y for x, y in zip(s, s[1:]))
        assert all(0 <= x < 7 for x in s)


def test_lexicographic_order_no_duplicates():
    r = subsequences(0, 6, 3)
    assert r == sorted(r)
    assert len({tuple(x) for x in r}) == len(r)
