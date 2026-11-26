import itertools
import math

import pytest

from subsequences import subsequences


def oracle(a, b, k):
    """Reference: all strictly ascending k-element combinations of range(a, b), in lexicographic order."""
    return [list(c) for c in itertools.combinations(range(a, b), k)]


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_spec_example_positional_args():
    assert subsequences(1, 5, 3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


# ---------------------------------------------------------------------------
# k == 0 base case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [(0, 0), (0, 5), (5, 0), (10, 1), (-3, 3), (7, 7)],
)
def test_k_zero_returns_single_empty_list(a, b):
    assert subsequences(a, b, 0) == [[]]


def test_k_zero_result_length_is_one():
    assert len(subsequences(0, 100, 0)) == 1


def test_k_zero_returned_list_is_fresh_each_call():
    first = subsequences(0, 3, 0)
    first[0].append(99)
    first.append([42])
    assert subsequences(0, 3, 0) == [[]]


# ---------------------------------------------------------------------------
# Empty results
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 0, 1),    # empty range
        (3, 3, 2),    # empty range
        (5, 1, 1),    # a > b
        (5, 1, 3),    # a > b
        (1, 3, 3),    # k exceeds range size (2)
        (0, 3, 4),    # k exceeds range size (3)
        (0, 1, 2),    # range size 1, k=2
        (-2, -1, 2),  # negative range, too small
    ],
)
def test_empty_when_no_subsequence_fits(a, b, k):
    assert subsequences(a, b, k) == []


# ---------------------------------------------------------------------------
# Boundary: k equals range size
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (0, 1, [[0]]),
        (2, 6, [[2, 3, 4, 5]]),
        (-2, 1, [[-2, -1, 0]]),
    ],
)
def test_k_equals_range_size_gives_single_sequence(a, b, expected):
    assert subsequences(a, b, b - a) == expected


# ---------------------------------------------------------------------------
# k == 1
# ---------------------------------------------------------------------------

def test_k1_returns_singletons():
    assert subsequences(2, 6, 1) == [[2], [3], [4], [5]]


def test_k1_length_equals_range_size():
    assert len(subsequences(-4, 9, 1)) == 13


def test_k1_single_element_range():
    assert subsequences(7, 8, 1) == [[7]]


# ---------------------------------------------------------------------------
# Bounds semantics: a inclusive, b exclusive
# ---------------------------------------------------------------------------

def test_lower_bound_is_inclusive():
    result = subsequences(0, 4, 2)
    assert any(seq[0] == 0 for seq in result)


def test_upper_bound_is_exclusive_k1():
    assert subsequences(0, 3, 1) == [[0], [1], [2]]
    assert [3] not in subsequences(0, 3, 1)


def test_upper_bound_is_exclusive_k2():
    result = subsequences(0, 4, 2)
    assert max(max(seq) for seq in result) == 3
    assert all(4 not in seq for seq in result)


def test_small_k2_exact_values():
    assert subsequences(0, 4, 2) == [
        [0, 1], [0, 2], [0, 3],
        [1, 2], [1, 3],
        [2, 3],
    ]


# ---------------------------------------------------------------------------
# Negative and mixed-sign ranges
# ---------------------------------------------------------------------------

def test_negative_range_exact_values():
    assert subsequences(-2, 1, 2) == [[-2, -1], [-2, 0], [-1, 0]]


def test_range_spanning_zero_k3():
    assert subsequences(-1, 2, 3) == [[-1, 0, 1]]


# ---------------------------------------------------------------------------
# Property checks against stdlib oracle
# ---------------------------------------------------------------------------

GRID = [
    (a, b, k)
    for a in range(-3, 4)
    for b in range(-3, 6)
    for k in range(0, 5)
]


@pytest.mark.parametrize("a, b, k", GRID)
def test_matches_combinations_oracle(a, b, k):
    assert subsequences(a, b, k) == oracle(a, b, k)


@pytest.mark.parametrize("a, b, k", GRID)
def test_count_equals_binomial_coefficient(a, b, k):
    n = max(b - a, 0)
    assert len(subsequences(a, b, k)) == math.comb(n, k)


@pytest.mark.parametrize("a, b, k", [g for g in GRID if g[2] > 0])
def test_every_sequence_has_length_k(a, b, k):
    assert all(len(seq) == k for seq in subsequences(a, b, k))


@pytest.mark.parametrize("a, b, k", [g for g in GRID if g[2] > 0])
def test_every_sequence_strictly_ascending_and_in_range(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(a <= x < b for x in seq)
        assert all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))


@pytest.mark.parametrize("a, b, k", [g for g in GRID if g[2] > 0])
def test_no_duplicate_sequences(a, b, k):
    result = subsequences(a, b, k)
    assert len(result) == len({tuple(s) for s in result})


@pytest.mark.parametrize("a, b, k", [g for g in GRID if g[2] > 0])
def test_output_is_lexicographically_sorted(a, b, k):
    result = subsequences(a, b, k)
    assert result == sorted(result)


def test_elements_are_lists_of_ints():
    result = subsequences(0, 5, 3)
    assert isinstance(result, list)
    for seq in result:
        assert isinstance(seq, list)
        assert all(type(x) is int for x in seq)


# ---------------------------------------------------------------------------
# Larger cases (still fast)
# ---------------------------------------------------------------------------

def test_larger_case_count_and_first_last():
    result = subsequences(0, 20, 5)
    assert len(result) == math.comb(20, 5)
    assert result[0] == [0, 1, 2, 3, 4]
    assert result[-1] == [15, 16, 17, 18, 19]


def test_larger_case_matches_oracle():
    assert subsequences(0, 15, 4) == oracle(0, 15, 4)


# ---------------------------------------------------------------------------
# Repeatability and independence of returned objects
# ---------------------------------------------------------------------------

def test_repeated_calls_are_identical():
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
