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
        (0, 3, 1, [[0], [1], [2]]),
        (5, 8, 1, [[5], [6], [7]]),
        (0, 3, 2, [[0, 1], [0, 2], [1, 2]]),
        (0, 3, 3, [[0, 1, 2]]),
        (10, 12, 2, [[10, 11]]),
        (
            0,
            4,
            2,
            [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]],
        ),
        (-3, 0, 2, [[-3, -2], [-3, -1], [-2, -1]]),
        (-1, 2, 1, [[-1], [0], [1]]),
        (-2, 2, 3, [[-2, -1, 0], [-2, -1, 1], [-2, 0, 1], [-1, 0, 1]]),
        (-5, -2, 3, [[-5, -4, -3]]),
    ],
)
def test_exact_results(a, b, k, expected):
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 3, 4),
        (0, 1, 2),
        (1, 5, 5),
        (1, 5, 10),
        (0, 0, 1),
        (4, 4, 2),
        (5, 3, 1),
        (5, 3, 2),
        (0, -10, 3),
    ],
)
def test_no_subsequences_possible(a, b, k):
    assert subsequences(a, b, k) == []


@pytest.mark.parametrize("a, b", [(0, 0), (1, 5), (5, 1), (-3, 3)])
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
        (3, 10, 4),
        (-4, 5, 4),
        (0, 12, 5),
        (100, 108, 3),
    ],
)
def test_matches_combinations_in_lexicographic_order(a, b, k):
    expected = [list(c) for c in combinations(range(a, b), k)]
    result = subsequences(a, b, k)
    assert result == expected
    assert len(result) == comb(b - a, k)


def test_upper_bound_is_excluded_and_lower_bound_included():
    result = subsequences(2, 7, 2)
    values = {x for seq in result for x in seq}
    assert values == {2, 3, 4, 5, 6}


def test_returns_lists_of_lists():
    result = subsequences(0, 4, 2)
    assert type(result) is list
    assert all(type(seq) is list for seq in result)


def test_inner_lists_are_independent():
    result = subsequences(0, 4, 2)
    result[0].append(99)
    assert result[1:] == [[0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]


def test_repeated_calls_do_not_share_state():
    first = subsequences(0, 3, 2)
    first[0].append(99)
    first.append([42])
    assert subsequences(0, 3, 2) == [[0, 1], [0, 2], [1, 2]]


def test_zero_length_result_is_fresh_each_call():
    first = subsequences(0, 3, 0)
    first[0].append(1)
    assert subsequences(0, 3, 0) == [[]]
