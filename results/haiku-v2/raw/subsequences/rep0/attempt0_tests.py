import itertools
import math

import pytest

from subsequences import subsequences


def reference(a, b, k):
    """Stdlib oracle: strictly ascending k-tuples from range(a, b)."""
    return [list(c) for c in itertools.combinations(range(a, b), k)]


# --- Spec example and exact small outputs -------------------------------

def test_spec_example_exact():
    assert subsequences(a=1, b=5, k=3) == [
        [1, 2, 3],
        [1, 2, 4],
        [1, 3, 4],
        [2, 3, 4],
    ]


@pytest.mark.parametrize(
    "a, b, k, expected",
    [
        (0, 3, 1, [[0], [1], [2]]),
        (0, 3, 2, [[0, 1], [0, 2], [1, 2]]),
        (0, 3, 3, [[0, 1, 2]]),
        (0, 4, 2, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]),
        (5, 7, 1, [[5], [6]]),
        (5, 7, 2, [[5, 6]]),
        (-3, 0, 2, [[-3, -2], [-3, -1], [-2, -1]]),
        (-2, 1, 1, [[-2], [-1], [0]]),
        (-1, 2, 3, [[-1, 0, 1]]),
    ],
)
def test_exact_small_outputs(a, b, k, expected):
    assert subsequences(a, b, k) == expected


# --- k == 0 ------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b",
    [(0, 0), (0, 5), (5, 0), (3, 3), (-4, 4), (10, -10)],
)
def test_k_zero_returns_single_empty_sequence(a, b):
    assert subsequences(a, b, 0) == [[]]


def test_k_zero_result_has_one_element():
    result = subsequences(1, 5, 0)
    assert len(result) == 1
    assert result[0] == []


# --- Empty results -----------------------------------------------------

@pytest.mark.parametrize("k", [1, 2, 5])
def test_empty_range_gives_empty_list(k):
    assert subsequences(4, 4, k) == []


@pytest.mark.parametrize("k", [1, 2, 3])
def test_reversed_range_gives_empty_list(k):
    assert subsequences(5, 2, k) == []


@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 3, 4),
        (0, 3, 10),
        (1, 2, 2),
        (0, 1, 2),
        (-2, 0, 3),
    ],
)
def test_k_larger_than_range_gives_empty_list(a, b, k):
    assert subsequences(a, b, k) == []


# --- Boundary: k exactly equals or nearly equals the range size --------

@pytest.mark.parametrize(
    "a, b",
    [(0, 1), (0, 4), (3, 9), (-5, -2), (-3, 3)],
)
def test_k_equal_to_range_size_gives_whole_range(a, b):
    k = b - a
    assert subsequences(a, b, k) == [list(range(a, b))]


@pytest.mark.parametrize("a, b", [(0, 4), (3, 9), (-5, 0)])
def test_k_one_less_than_range_size(a, b):
    k = b - a - 1
    expected = reference(a, b, k)
    assert subsequences(a, b, k) == expected
    assert len(expected) == b - a  # C(n, n-1) == n


def test_single_element_range_k_one():
    assert subsequences(7, 8, 1) == [[7]]


# --- k == 1 ------------------------------------------------------------

@pytest.mark.parametrize("a, b", [(0, 1), (0, 5), (-3, 2), (10, 15)])
def test_k_one_gives_each_element_as_singleton(a, b):
    assert subsequences(a, b, 1) == [[x] for x in range(a, b)]


# --- Count matches binomial coefficient --------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 5, 1),
        (0, 5, 2),
        (0, 5, 3),
        (0, 5, 4),
        (0, 8, 3),
        (-4, 4, 2),
        (2, 12, 5),
        (0, 16, 8),
    ],
)
def test_count_matches_binomial(a, b, k):
    result = subsequences(a, b, k)
    assert len(result) == math.comb(b - a, k)


# --- Agreement with stdlib oracle --------------------------------------

@pytest.mark.parametrize("a", [-2, 0, 3])
@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 6, 7])
@pytest.mark.parametrize("k", [1, 2, 3, 4, 5])
def test_matches_itertools_combinations(a, n, k):
    b = a + n
    assert subsequences(a, b, k) == reference(a, b, k)


def test_larger_case_matches_combinations_exactly():
    # C(12, 6) = 924 sequences; quick to generate.
    assert subsequences(0, 12, 6) == reference(0, 12, 6)


# --- Structural invariants ---------------------------------------------

@pytest.mark.parametrize(
    "a, b, k", [(0, 9, 4), (-5, 5, 3), (2, 11, 1), (1, 10, 9)]
)
def test_each_sequence_has_length_k(a, b, k):
    for seq in subsequences(a, b, k):
        assert len(seq) == k


@pytest.mark.parametrize(
    "a, b, k", [(0, 9, 4), (-5, 5, 3), (2, 11, 1), (1, 10, 9)]
)
def test_each_sequence_strictly_ascending(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))


@pytest.mark.parametrize(
    "a, b, k", [(0, 9, 4), (-5, 5, 3), (2, 11, 1), (1, 10, 9)]
)
def test_all_elements_within_range(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(a <= x < b for x in seq)


@pytest.mark.parametrize(
    "a, b, k", [(0, 9, 4), (-5, 5, 3), (2, 11, 1), (1, 10, 9)]
)
def test_no_duplicate_sequences(a, b, k):
    result = subsequences(a, b, k)
    as_tuples = [tuple(s) for s in result]
    assert len(as_tuples) == len(set(as_tuples))


@pytest.mark.parametrize(
    "a, b, k", [(0, 9, 4), (-5, 5, 3), (2, 11, 1)]
)
def test_output_is_lexicographically_sorted(a, b, k):
    result = subsequences(a, b, k)
    assert result == sorted(result)


@pytest.mark.parametrize("a, b, k", [(0, 6, 2), (-3, 4, 3)])
def test_first_and_last_sequences(a, b, k):
    result = subsequences(a, b, k)
    assert result[0] == list(range(a, a + k))
    assert result[-1] == list(range(b - k, b))


def test_result_is_list_of_lists_of_ints():
    result = subsequences(0, 5, 3)
    assert isinstance(result, list)
    for seq in result:
        assert isinstance(seq, list)
        for x in seq:
            assert isinstance(x, int)


def test_elements_are_plain_ints_not_bools_or_floats():
    for seq in subsequences(0, 4, 2):
        for x in seq:
            assert type(x) is int


# --- Independence between calls ----------------------------------------

def test_repeated_calls_return_equal_results():
    first = subsequences(0, 6, 3)
    second = subsequences(0, 6, 3)
    assert first == second


def test_mutating_result_does_not_affect_later_calls():
    first = subsequences(0, 5, 2)
    expected = reference(0, 5, 2)
    first[0].append(999)
    first.append([-1])
    assert subsequences(0, 5, 2) == expected


def test_interleaved_calls_do_not_interfere():
    a1 = subsequences(0, 5, 2)
    b1 = subsequences(3, 8, 2)
    a2 = subsequences(0, 5, 2)
    assert a1 == a2 == reference(0, 5, 2)
    assert b1 == reference(3, 8, 2)


# --- Error conditions --------------------------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (1.5, 5, 2),
        (1, 5.5, 2),
        (1, 5, 2.0),
    ],
)
def test_non_int_arguments_raise_type_error(a, b, k):
    with pytest.raises(TypeError):
        subsequences(a, b, k)
