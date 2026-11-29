import itertools
import math

import pytest

from subsequences import subsequences


# ---------- Exact expected values ----------

def test_spec_example_a1_b5_k3():
    assert subsequences(a=1, b=5, k=3) == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]


def test_positional_arguments_match_keyword_arguments():
    assert subsequences(1, 5, 3) == subsequences(a=1, b=5, k=3)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (1, 4, [[1], [2], [3]]),
        (0, 3, [[0], [1], [2]]),
        (-2, 1, [[-2], [-1], [0]]),
    ],
)
def test_k1_returns_each_element_as_singleton(a, b, expected):
    assert subsequences(a, b, 1) == expected


def test_k2_zero_based_range_exact():
    assert subsequences(0, 4, 2) == [
        [0, 1], [0, 2], [0, 3],
        [1, 2], [1, 3],
        [2, 3],
    ]


def test_k2_offset_range_exact():
    assert subsequences(100, 103, 2) == [[100, 101], [100, 102], [101, 102]]


def test_negative_values_exact():
    assert subsequences(-3, 0, 2) == [[-3, -2], [-3, -1], [-2, -1]]


def test_k3_range_of_five_exact_count_and_values():
    result = subsequences(0, 5, 3)
    assert len(result) == 10
    assert result[0] == [0, 1, 2]
    assert result[-1] == [2, 3, 4]


# ---------- k == 0 behaviour ----------

@pytest.mark.parametrize(
    "a, b",
    [
        (0, 0),
        (1, 5),
        (5, 2),
        (-4, -4),
        (7, 7),
    ],
)
def test_k0_returns_single_empty_sequence_regardless_of_range(a, b):
    assert subsequences(a, b, 0) == [[]]


def test_k0_result_is_list_containing_one_empty_list():
    result = subsequences(0, 10, 0)
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0] == []


# ---------- Empty results and boundaries ----------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (1, 3, 3),   # range has 2 elements, need 3
        (0, 0, 1),   # empty range
        (5, 5, 1),   # empty range
        (5, 2, 1),   # reversed range
        (0, 2, 5),   # far too few elements
        (3, 4, 2),   # one element, need two
    ],
)
def test_returns_empty_list_when_no_subsequence_fits(a, b, k):
    assert subsequences(a, b, k) == []


def test_exact_fit_b_minus_a_equals_k_gives_single_sequence():
    assert subsequences(1, 4, 3) == [[1, 2, 3]]


def test_exact_fit_k1_single_element_range():
    assert subsequences(7, 8, 1) == [[7]]


def test_upper_bound_is_exclusive_k1():
    result = subsequences(0, 3, 1)
    assert 3 not in [x for seq in result for x in seq]
    assert result == [[0], [1], [2]]


def test_upper_bound_is_exclusive_k2():
    result = subsequences(0, 3, 2)
    assert all(max(seq) <= 2 for seq in result)
    assert result == [[0, 1], [0, 2], [1, 2]]


def test_lower_bound_is_inclusive_k2():
    result = subsequences(4, 7, 2)
    assert result[0] == [4, 5]
    assert all(min(seq) >= 4 for seq in result)


def test_one_less_than_fit_returns_empty_for_k3():
    assert subsequences(0, 2, 3) == []


# ---------- Oracle comparison with itertools.combinations ----------

@pytest.mark.parametrize("n", range(0, 9))
@pytest.mark.parametrize("k", range(0, 10))
def test_matches_itertools_combinations(n, k):
    a = -2
    b = a + n
    if k == 0:
        expected = [[]]
    else:
        expected = [list(t) for t in itertools.combinations(range(a, b), k)]
    assert subsequences(a, b, k) == expected


@pytest.mark.parametrize("n", range(0, 15))
@pytest.mark.parametrize("k", range(1, 6))
def test_count_equals_binomial_coefficient(n, k):
    a = 10
    b = a + n
    assert len(subsequences(a, b, k)) == math.comb(n, k)


# ---------- Structural properties ----------

@pytest.mark.parametrize(
    "a, b, k",
    [(0, 6, 2), (1, 7, 3), (-5, 3, 4), (0, 10, 5)],
)
def test_every_sequence_has_length_k(a, b, k):
    assert all(len(seq) == k for seq in subsequences(a, b, k))


@pytest.mark.parametrize(
    "a, b, k",
    [(0, 6, 2), (1, 7, 3), (-5, 3, 4), (0, 10, 5)],
)
def test_every_sequence_is_strictly_ascending(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))


@pytest.mark.parametrize(
    "a, b, k",
    [(0, 6, 2), (1, 7, 3), (-5, 3, 4), (0, 10, 5)],
)
def test_every_element_lies_in_half_open_range(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(a <= x < b for x in seq)


@pytest.mark.parametrize(
    "a, b, k",
    [(0, 6, 2), (1, 7, 3), (-5, 3, 4), (0, 10, 5)],
)
def test_no_duplicate_sequences(a, b, k):
    result = subsequences(a, b, k)
    as_tuples = [tuple(seq) for seq in result]
    assert len(as_tuples) == len(set(as_tuples))


@pytest.mark.parametrize(
    "a, b, k",
    [(0, 6, 2), (1, 7, 3), (-5, 3, 4), (0, 10, 5)],
)
def test_output_is_in_lexicographic_order(a, b, k):
    result = subsequences(a, b, k)
    assert result == sorted(result)


def test_elements_are_ints_not_tuples():
    result = subsequences(0, 5, 2)
    assert isinstance(result, list)
    for seq in result:
        assert isinstance(seq, list)
        assert all(type(x) is int for x in seq)


def test_result_is_a_list_for_nonempty_case():
    assert isinstance(subsequences(0, 4, 2), list)


def test_result_is_a_list_for_empty_case():
    assert isinstance(subsequences(0, 1, 2), list)


# ---------- Independence between calls ----------

def test_repeated_calls_return_equal_results():
    first = subsequences(0, 6, 3)
    second = subsequences(0, 6, 3)
    assert first == second


def test_mutating_result_does_not_affect_later_calls():
    first = subsequences(0, 5, 2)
    first[0].append(999)
    first.append([-1, -1])
    second = subsequences(0, 5, 2)
    assert second == [list(t) for t in itertools.combinations(range(0, 5), 2)]


def test_different_arguments_do_not_leak_between_calls():
    subsequences(0, 10, 4)
    assert subsequences(0, 3, 1) == [[0], [1], [2]]
    assert subsequences(5, 5, 2) == []


# ---------- Larger, still-fast inputs ----------

def test_moderate_size_count_and_endpoints():
    result = subsequences(0, 20, 3)
    assert len(result) == math.comb(20, 3)
    assert result[0] == [0, 1, 2]
    assert result[-1] == [17, 18, 19]


def test_moderate_size_k_equals_range_length_minus_one():
    result = subsequences(0, 12, 11)
    assert len(result) == 12
    assert result[0] == list(range(0, 11))
    assert result[-1] == list(range(1, 12))
