import itertools
import math

import pytest

from subsequences import subsequences


def oracle(a, b, k):
    """Reference: strictly ascending k-element combinations of range(a, b), lexicographic order."""
    return [list(c) for c in itertools.combinations(range(a, b), k)]


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example_keyword_args():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_spec_example_positional_args():
    assert subsequences(1, 5, 3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


# ---------------------------------------------------------------------------
# k == 0 base case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b", [(0, 0), (0, 5), (5, 0), (10, 1), (-3, 3), (7, 7)])
def test_k_zero_returns_single_empty_list(a, b):
    assert subsequences(a, b, 0) == [[]]


def test_k_zero_result_is_fresh_each_call():
    first = subsequences(0, 3, 0)
    first[0].append(99)
    first.append([42])
    assert subsequences(0, 3, 0) == [[]]


# ---------------------------------------------------------------------------
# Empty results when no subsequence fits
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 0, 1),    # empty range
        (3, 3, 2),    # empty range
        (5, 1, 1),    # a > b
        (5, 1, 3),    # a > b
        (1, 3, 3),    # k exceeds range size 2
        (0, 3, 4),    # k exceeds range size 3
        (0, 1, 2),    # range size 1, k=2
        (-2, -1, 2),  # negative range, too small
        (0, 100, 200),  # k far exceeds range
    ],
)
def test_empty_when_no_subsequence_fits(a, b, k):
    assert subsequences(a, b, k) == []


# ---------------------------------------------------------------------------
# Boundary: k equals range size gives exactly one sequence (the whole range)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (0, 1, [[0]]),
        (2, 6, [[2, 3, 4, 5]]),
        (-2, 1, [[-2, -1, 0]]),
    ],
)
def test_k_equals_range_size_gives_whole_range(a, b, expected):
    assert subsequences(a, b, b - a) == expected


# ---------------------------------------------------------------------------
# k == 1
# ---------------------------------------------------------------------------

def test_k1_returns_singletons():
    assert subsequences(2, 6, 1) == [[2], [3], [4], [5]]


def test_k1_single_element_range():
    assert subsequences(7, 8, 1) == [[7]]


def test_k1_negative_range():
    assert subsequences(-3, 0, 1) == [[-3], [-2], [-1]]


def test_k1_large_range_length_and_ends():
    result = subsequences(0, 100, 1)
    assert len(result) == 100
    assert result[0] == [0]
    assert result[-1] == [99]


# ---------------------------------------------------------------------------
# Bounds: a inclusive, b exclusive
# ---------------------------------------------------------------------------

def test_lower_bound_inclusive_k1():
    assert subsequences(0, 3, 1)[0] == [0]


def test_upper_bound_exclusive_k1():
    result = subsequences(0, 3, 1)
    assert result == [[0], [1], [2]]
    assert [3] not in result


def test_upper_bound_exclusive_k2_exact():
    assert subsequences(0, 4, 2) == [
        [0, 1], [0, 2], [0, 3],
        [1, 2], [1, 3],
        [2, 3],
    ]


def test_lower_bound_inclusive_k2():
    result = subsequences(0, 4, 2)
    assert result[0] == [0, 1]
    assert all(seq[0] >= 0 for seq in result)


def test_k3_exact_values():
    assert subsequences(0, 5, 3) == [
        [0, 1, 2], [0, 1, 3], [0, 1, 4],
        [0, 2, 3], [0, 2, 4],
        [0, 3, 4],
        [1, 2, 3], [1, 2, 4],
        [1, 3, 4],
        [2, 3, 4],
    ]


def test_start_offset_not_applied_twice():
    # Catches implementations that shift the range start incorrectly in recursion.
    assert subsequences(5, 8, 2) == [[5, 6], [5, 7], [6, 7]]


# ---------------------------------------------------------------------------
# Negative and mixed-sign ranges
# ---------------------------------------------------------------------------

def test_negative_range_exact_values():
    assert subsequences(-2, 1, 2) == [[-2, -1], [-2, 0], [-1, 0]]


def test_range_spanning_zero_k3():
    assert subsequences(-1, 2, 3) == [[-1, 0, 1]]


# ---------------------------------------------------------------------------
# Oracle comparison over a modest grid (kept small for speed)
# ---------------------------------------------------------------------------

GRID = [
    (a, b, k)
    for a in range(-2, 3)
    for b in range(-2, 5)
    for k in range(0, 4)
]

GRID_POSITIVE_K = [g for g in GRID if g[2] > 0]


@pytest.mark.parametrize("a, b, k", GRID)
def test_matches_combinations_oracle(a, b, k):
    assert subsequences(a, b, k) == oracle(a, b, k)


@pytest.mark.parametrize("a, b, k", GRID)
def test_count_equals_binomial_coefficient(a, b, k):
    n = max(b - a, 0)
    assert len(subsequences(a, b, k)) == math.comb(n, k)


@pytest.mark.parametrize("a, b, k", GRID_POSITIVE_K)
def test_every_sequence_has_length_k(a, b, k):
    assert all(len(seq) == k for seq in subsequences(a, b, k))


@pytest.mark.parametrize("a, b, k", GRID_POSITIVE_K)
def test_every_sequence_in_range_and_strictly_ascending(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(a <= x < b for x in seq)
        assert all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))


@pytest.mark.parametrize("a, b, k", GRID_POSITIVE_K)
def test_output_is_unique_and_lexicographically_sorted(a, b, k):
    result = subsequences(a, b, k)
    assert len({tuple(s) for s in result}) == len(result)
    assert result == sorted(result)


def test_result_and_elements_types():
    result = subsequences(0, 5, 3)
    assert type(result) is list
    for seq in result:
        assert type(seq) is list
        assert all(type(x) is int for x in seq)


# ---------------------------------------------------------------------------
# Larger cases (still fast)
# ---------------------------------------------------------------------------

def test_larger_case_count_first_last():
    result = subsequences(0, 20, 5)
    assert len(result) == math.comb(20, 5)
    assert result[0] == [0, 1, 2, 3, 4]
    assert result[-1] == [15, 16, 17, 18, 19]


def test_larger_case_matches_oracle():
    assert subsequences(0, 15, 4) == oracle(0, 15, 4)


def test_moderate_k2_count():
    assert len(subsequences(0, 30, 2)) == math.comb(30, 2) == 435


# ---------------------------------------------------------------------------
# Repeatability and independence of returned objects
# ---------------------------------------------------------------------------

def test_repeated_calls_identical():
    assert subsequences(1, 7, 3) == subsequences(1, 7, 3)


def test_returned_sequences_are_independent_objects():
    result = subsequences(0, 4, 2)
    result[0].append(100)
    result[1][0] = -5
    assert subsequences(0, 4, 2) == [
        [0, 1], [0, 2], [0, 3],
        [1, 2], [1, 3],
        [2, 3],
    ]


# ---------------------------------------------------------------------------
# Error conditions: non-integer arguments
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("k", [1.5, 2.0, "2", None])
def test_non_int_k_raises_type_error(k):
    with pytest.raises(TypeError):
        subsequences(0, 5, k)


@pytest.mark.parametrize("a", [0.5, 1.0, "1", None])
def test_non_int_a_raises_type_error(a):
    with pytest.raises(TypeError):
        subsequences(a, 5, 2)


@pytest.mark.parametrize("b", [5.0, 5.5, "5", None])
def test_non_int_b_raises_type_error(b):
    with pytest.raises(TypeError):
        subsequences(0, b, 2)
