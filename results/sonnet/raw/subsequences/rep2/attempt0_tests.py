from itertools import combinations

import pytest

from subsequences import subsequences


def test_spec_example():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_k_one():
    assert subsequences(1, 4, 1) == [[1], [2], [3]]


def test_k_equals_range_size():
    assert subsequences(1, 4, 3) == [[1, 2, 3]]


def test_k_greater_than_range_size():
    assert subsequences(1, 4, 4) == []


def test_k_much_greater_than_range():
    assert subsequences(0, 2, 5) == []


def test_k_two():
    assert subsequences(0, 4, 2) == [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]


def test_k_zero():
    assert subsequences(1, 5, 0) == [[]]


def test_empty_range_k1():
    assert subsequences(3, 3, 1) == []


def test_reversed_range():
    assert subsequences(5, 1, 2) == []


def test_single_element_range_k1():
    assert subsequences(7, 8, 1) == [[7]]


def test_negative_range():
    assert subsequences(-3, 1, 2) == [
        [-3, -2], [-3, -1], [-3, 0], [-2, -1], [-2, 0], [-1, 0]
    ]


def test_negative_k1():
    assert subsequences(-2, 1, 1) == [[-2], [-1], [0]]


def test_upper_bound_exclusive():
    res = subsequences(0, 5, 1)
    assert [5] not in res
    assert res == [[0], [1], [2], [3], [4]]


def test_lower_bound_inclusive():
    res = subsequences(2, 6, 2)
    assert res[0] == [2, 3]
    assert res[-1] == [4, 5]


@pytest.mark.parametrize("a,b,k", [
    (0, 5, 2), (0, 6, 3), (1, 7, 4), (0, 7, 7), (-2, 4, 3), (0, 6, 1), (0, 5, 5),
])
def test_matches_itertools(a, b, k):
    expected = [list(c) for c in combinations(range(a, b), k)]
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize("a,b,k,count", [
    (0, 6, 3, 20), (0, 8, 4, 70), (0, 5, 2, 10), (0, 10, 5, 252),
])
def test_counts(a, b, k, count):
    res = subsequences(a, b, k)
    assert len(res) == count
    assert len({tuple(r) for r in res}) == count


def test_strictly_ascending_and_in_range():
    for seq in subsequences(3, 9, 3):
        assert len(seq) == 3
        assert all(x < y for x, y in zip(seq, seq[1:]))
        assert all(3 <= x < 9 for x in seq)


def test_lexicographic_order():
    res = subsequences(0, 6, 3)
    assert res == sorted(res)
