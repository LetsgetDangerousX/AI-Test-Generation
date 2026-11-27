from itertools import combinations
from math import comb

import pytest

from subsequences import subsequences


def test_docstring_example():
    assert subsequences(a=1, b=5, k=3) == [
        [1, 2, 3],
        [1, 2, 4],
        [1, 3, 4],
        [2, 3, 4],
    ]


@pytest.mark.parametrize(
    "a, b, k, expected",
    [
        (0, 1, 1, [[0]]),
        (0, 4, 1, [[0], [1], [2], [3]]),
        (0, 3, 2, [[0, 1], [0, 2], [1, 2]]),
        (0, 4, 2, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]),
        (0, 3, 3, [[0, 1, 2]]),
        (5, 7, 2, [[5, 6]]),
        (10, 13, 2, [[10, 11], [10, 12], [11, 12]]),
        (-3, 0, 2, [[-3, -2], [-3, -1], [-2, -1]]),
        (-2, 2, 3, [[-2, -1, 0], [-2, -1, 1], [-2, 0, 1], [-1, 0, 1]]),
        (-1, 1, 1, [[-1], [0]]),
    ],
)
def test_exact_output(a, b, k, expected):
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 0, 1),
        (3, 3, 1),
        (3, 3, 2),
        (5, 2, 1),
        (5, 2, 3),
        (0, -4, 2),
        (0, 1, 2),
        (0, 3, 4),
        (1, 5, 5),
        (1, 5, 50),
        (-2, 1, 4),
    ],
)
def test_no_possible_sequences(a, b, k):
    assert subsequences(a, b, k) == []


@pytest.mark.parametrize("a, b", [(0, 5), (-4, 1), (100, 105)])
def test_k_equal_to_range_length_gives_whole_range(a, b):
    assert subsequences(a, b, b - a) == [list(range(a, b))]


def test_k_one_less_than_range_length():
    assert subsequences(0, 4, 3) == [
        [0, 1, 2],
        [0, 1, 3],
        [0, 2, 3],
        [1, 2, 3],
    ]


@pytest.mark.parametrize("a, b", [(0, 0), (1, 5), (5, 1)])
def test_zero_length_gives_single_empty_sequence(a, b):
    assert subsequences(a, b, 0) == [[]]


@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 6, 1),
        (0, 6, 3),
        (2, 10, 4),
        (-5, 5, 5),
        (0, 12, 6),
        (1000, 1008, 7),
    ],
)
def test_matches_itertools_combinations_in_order(a, b, k):
    expected = [list(c) for c in combinations(range(a, b), k)]
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize("n, k", [(5, 2), (8, 3), (10, 5), (12, 11)])
def test_count_is_binomial_coefficient(n, k):
    assert len(subsequences(0, n, k)) == comb(n, k)


def test_returns_list_of_lists():
    result = subsequences(0, 4, 2)
    assert type(result) is list
    assert all(type(item) is list for item in result)


def test_result_lists_are_independent():
    result = subsequences(0, 4, 2)
    result[0].append(99)
    assert result[1:] == [[0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]


def test_mutating_result_does_not_affect_later_calls():
    first = subsequences(0, 3, 2)
    first[0].append(99)
    first.append([42])
    assert subsequences(0, 3, 2) == [[0, 1], [0, 2], [1, 2]]
