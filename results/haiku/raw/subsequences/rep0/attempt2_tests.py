import itertools
import math

import pytest

from subsequences import subsequences


def oracle(a, b, k):
    """Reference answer: all k-combinations of range(a, b), in lexicographic order."""
    return [list(c) for c in itertools.combinations(range(a, b), k)]


# Small deterministic grid. Kept modest so the total test count and runtime stay low.
SMALL_GRID = [
    (a, b, k)
    for a in (-2, 0, 3)
    for b in range(-2, 6)
    for k in range(0, 5)
]


# ---------- Spec example and literal expected values ----------

def test_spec_example_exact_with_keyword_args():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_spec_example_exact_with_positional_args():
    assert subsequences(1, 5, 3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_k1_returns_singletons_in_order():
    assert subsequences(1, 5, 1) == [[1], [2], [3], [4]]


def test_k2_literal_from_zero():
    assert subsequences(0, 4, 2) == [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]


def test_k2_with_negative_start_literal():
    assert subsequences(-2, 2, 2) == [
        [-2, -1], [-2, 0], [-2, 1], [-1, 0], [-1, 1], [0, 1],
    ]


def test_k3_literal_from_zero():
    assert subsequences(0, 5, 3) == [
        [0, 1, 2], [0, 1, 3], [0, 1, 4], [0, 2, 3], [0, 2, 4],
        [0, 3, 4], [1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4],
    ]


# ---------- Boundary semantics ----------

def test_upper_bound_b_is_exclusive():
    result = subsequences(1, 3, 1)
    assert result == [[1], [2]]
    assert all(3 not in seq for seq in result)


def test_lower_bound_a_is_inclusive():
    result = subsequences(1, 3, 1)
    assert [1] in result
    assert [0] not in result


def test_k1_first_and_last_elements():
    result = subsequences(2, 7, 1)
    assert result[0] == [2]
    assert result[-1] == [6]
    assert len(result) == 5


def test_k_equal_to_range_length_gives_full_range_once():
    assert subsequences(3, 6, 3) == [[3, 4, 5]]


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_first_sequence_is_consecutive_from_a(k):
    result = subsequences(2, 10, k)
    assert result[0] == list(range(2, 2 + k))


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_last_sequence_is_consecutive_ending_at_b_minus_one(k):
    result = subsequences(2, 10, k)
    assert result[-1] == list(range(10 - k, 10))


def test_no_sequence_contains_b_or_values_below_a():
    result = subsequences(-2, 4, 3)
    assert all(-2 <= x < 4 for seq in result for x in seq)


# ---------- Exact-fit and boundary-count cases ----------

@pytest.mark.parametrize(
    "a, b, k, expected",
    [
        (1, 2, 1, [[1]]),
        (1, 3, 2, [[1, 2]]),
        (0, 2, 2, [[0, 1]]),
        (1, 4, 3, [[1, 2, 3]]),
        (-1, 1, 2, [[-1, 0]]),
    ],
)
def test_exactly_enough_elements_gives_single_sequence(a, b, k, expected):
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize(
    "a, b, k, count",
    [
        (0, 4, 1, 4),
        (0, 4, 2, 6),
        (0, 4, 3, 4),
        (0, 4, 4, 1),
        (0, 4, 5, 0),
        (-3, 3, 2, 15),
    ],
)
def test_exact_counts_for_fixed_range(a, b, k, count):
    assert len(subsequences(a, b, k)) == count


# ---------- Empty-result cases ----------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (3, 3, 1),    # empty range
        (1, 1, 1),    # empty range
        (5, 1, 1),    # b < a
        (1, 3, 3),    # k larger than number of elements
        (0, 0, 2),    # empty range, k=2
        (2, 4, 4),    # k larger than number of elements
        (10, 3, 2),   # b far below a
        (0, 1, 2),    # single element, k=2
    ],
)
def test_empty_when_not_enough_elements(a, b, k):
    assert subsequences(a, b, k) == []


# ---------- k == 0 behaviour ----------

@pytest.mark.parametrize(
    "a, b",
    [(1, 5), (5, 1), (0, 0), (-3, 3), (4, 4)],
)
def test_k_zero_returns_single_empty_sequence(a, b):
    assert subsequences(a, b, 0) == [[]]


def test_k_zero_inner_element_is_list_type():
    result = subsequences(0, 3, 0)
    assert isinstance(result, list)
    assert len(result) == 1
    assert isinstance(result[0], list)
    assert result[0] == []


# ---------- Oracle comparison over a small grid ----------
# Loops over the grid inside a single test per property, so the total
# test count stays small while every triple is still checked.

def test_grid_matches_combinations_oracle():
    for a, b, k in SMALL_GRID:
        assert subsequences(a, b, k) == oracle(a, b, k), (a, b, k)


def test_grid_result_count_is_binomial():
    for a, b, k in SMALL_GRID:
        n = max(b - a, 0)
        assert len(subsequences(a, b, k)) == math.comb(n, k), (a, b, k)


def test_grid_every_sequence_is_strictly_ascending_within_range():
    for a, b, k in SMALL_GRID:
        for seq in subsequences(a, b, k):
            assert len(seq) == k, (a, b, k, seq)
            assert all(a <= x < b for x in seq), (a, b, k, seq)
            assert all(seq[i] < seq[i + 1] for i in range(len(seq) - 1)), (a, b, k, seq)


def test_grid_no_duplicates_and_lexicographically_sorted():
    for a, b, k in SMALL_GRID:
        result = subsequences(a, b, k)
        assert len(result) == len({tuple(s) for s in result}), (a, b, k)
        assert result == sorted(result), (a, b, k)


def test_grid_elements_are_plain_ints_in_list_containers():
    for a, b, k in SMALL_GRID:
        result = subsequences(a, b, k)
        assert isinstance(result, list), (a, b, k)
        for seq in result:
            assert isinstance(seq, list), (a, b, k)
            assert all(type(x) is int for x in seq), (a, b, k, seq)


# ---------- Medium and deeper cases (kept small for speed) ----------

def test_medium_case_count_and_oracle():
    result = subsequences(0, 12, 4)
    assert len(result) == math.comb(12, 4) == 495
    assert result == oracle(0, 12, 4)


def test_medium_case_first_and_last_exact():
    result = subsequences(0, 12, 4)
    assert result[0] == [0, 1, 2, 3]
    assert result[-1] == [8, 9, 10, 11]


def test_deep_recursion_full_range_single_sequence():
    assert subsequences(0, 40, 40) == [list(range(40))]


def test_deep_recursion_one_short_is_empty():
    assert subsequences(0, 39, 40) == []


# ---------- Result independence (no shared/cached state) ----------

def test_repeated_calls_are_equal_and_independent():
    first = subsequences(1, 5, 2)
    expected = [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]
    assert first == expected
    first[0].append(99)
    first.append([0, 0])
    second = subsequences(1, 5, 2)
    assert second == expected


def test_returned_inner_lists_are_distinct_objects():
    result = subsequences(0, 4, 2)
    ids = {id(seq) for seq in result}
    assert len(ids) == len(result)


# ---------- Error conditions ----------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (1.5, 5, 2),     # float start
        (1, 5.0, 2),     # float stop
        (1, 5, 2.0),     # float k
        (None, 5, 2),    # None start
        (1, "5", 2),     # string stop
    ],
)
def test_non_integer_arguments_raise_type_error(a, b, k):
    with pytest.raises(TypeError):
        subsequences(a, b, k)
