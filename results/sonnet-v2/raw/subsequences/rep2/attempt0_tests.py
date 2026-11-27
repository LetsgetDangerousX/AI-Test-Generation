import itertools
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
        (0, 3, 1, [[0], [1], [2]]),
        (5, 8, 1, [[5], [6], [7]]),
        (0, 3, 2, [[0, 1], [0, 2], [1, 2]]),
        (0, 4, 2, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]),
        (0, 3, 3, [[0, 1, 2]]),
        (10, 14, 4, [[10, 11, 12, 13]]),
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
        (0, 3, 4),
        (0, 1, 2),
        (1, 5, 5),
        (0, 3, 10),
        (0, 0, 1),
        (4, 4, 2),
        (5, 2, 1),
        (5, 2, 3),
        (0, -5, 2),
    ],
)
def test_no_possible_sequences_returns_empty_list(a, b, k):
    assert subsequences(a, b, k) == []


@pytest.mark.parametrize("a, b", [(0, 0), (1, 5), (5, 1)])
def test_zero_length_gives_single_empty_sequence(a, b):
    assert subsequences(a, b, 0) == [[]]


@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 6, 1),
        (0, 6, 2),
        (0, 6, 3),
        (0, 6, 5),
        (0, 6, 6),
        (3, 11, 4),
        (-7, 2, 5),
        (100, 107, 3),
        (0, 12, 6),
    ],
)
def test_matches_combinations_in_lexicographic_order(a, b, k):
    expected = [list(c) for c in itertools.combinations(range(a, b), k)]
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize("n, k", [(5, 2), (8, 4), (10, 3), (10, 9)])
def test_count_is_binomial_coefficient(n, k):
    assert len(subsequences(0, n, k)) == comb(n, k)


def test_each_sequence_is_ascending_in_range_and_unique():
    result = subsequences(2, 10, 4)
    for seq in result:
        assert len(seq) == 4
        assert all(x < y for x, y in zip(seq, seq[1:]))
        assert all(2 <= x < 10 for x in seq)
    assert len({tuple(seq) for seq in result}) == len(result)


def test_upper_bound_is_exclusive():
    result = subsequences(1, 4, 2)
    assert result == [[1, 2], [1, 3], [2, 3]]
    assert all(4 not in seq for seq in result)


def test_returned_sequences_are_independent_lists():
    result = subsequences(0, 4, 2)
    result[0].append(99)
    assert result[1:] == [[0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]


def test_repeated_calls_are_not_affected_by_mutation():
    first = subsequences(0, 3, 2)
    first.clear()
    assert subsequences(0, 3, 2) == [[0, 1], [0, 2], [1, 2]]


def test_zero_length_result_is_fresh_each_call():
    first = subsequences(0, 3, 0)
    first[0].append(1)
    assert subsequences(0, 3, 0) == [[]]
