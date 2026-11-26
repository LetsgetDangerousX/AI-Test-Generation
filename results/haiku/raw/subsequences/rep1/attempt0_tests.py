import itertools
import math

import pytest

from subsequences import subsequences


def oracle(a, b, k):
    """Reference answer: k-combinations of range(a, b), in lexicographic order."""
    return [list(c) for c in itertools.combinations(range(a, b), k)]


# --- Spec example -----------------------------------------------------------

def test_spec_example():
    assert subsequences(a=1, b=5, k=3) == [
        [1, 2, 3],
        [1, 2, 4],
        [1, 3, 4],
        [2, 3, 4],
    ]


# --- Hand-computed exact values ---------------------------------------------

@pytest.mark.parametrize(
    "a, b, k, expected",
    [
        (0, 3, 2, [[0, 1], [0, 2], [1, 2]]),
        (0, 4, 1, [[0], [1], [2], [3]]),
        (0, 4, 4, [[0, 1, 2, 3]]),
        (1, 5, 4, [[1, 2, 3, 4]]),
        (-2, 1, 2, [[-2, -1], [-2, 0], [-1, 0]]),
        (-1, 2, 1, [[-1], [0], [1]]),
        (0, 0, 0, [[]]),
        (7, 7, 0, [[]]),
    ],
)
def test_exact_values(a, b, k, expected):
    assert subsequences(a, b, k) == expected


# --- Empty results ----------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (2, 2, 1),   # empty range
        (5, 3, 1),   # reversed bounds
        (0, 4, 5),   # k larger than range size
        (1, 3, 3),   # k one more than range size
        (1, 3, 4),   # far too large
        (0, 0, 1),
    ],
)
def test_empty_result(a, b, k):
    assert subsequences(a, b, k) == []


# --- k == 0 ignores the bounds ----------------------------------------------

@pytest.mark.parametrize("a, b", [(0, 0), (5, -3), (10, 2), (-4, 4)])
def test_k_zero_returns_single_empty_sequence(a, b):
    assert subsequences(a, b, 0) == [[]]


# --- Boundary: k equals range size gives exactly one sequence ---------------

@pytest.mark.parametrize("a, b", [(0, 1), (0, 5), (-3, 0), (10, 13)])
def test_k_equals_range_size(a, b):
    k = b - a
    assert subsequences(a, b, k) == [list(range(a, b))]


# --- k == 1 returns each element as a singleton -----------------------------

def test_k_one_returns_singletons_in_order():
    assert subsequences(3, 8, 1) == [[3], [4], [5], [6], [7]]


# --- Agreement with the itertools oracle ------------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [
        (0, 6, 2),
        (0, 6, 3),
        (1, 7, 4),
        (-3, 4, 2),
        (-5, 0, 3),
        (2, 9, 5),
        (0, 10, 1),
        (0, 10, 9),
    ],
)
def test_matches_combinations_oracle(a, b, k):
    assert subsequences(a, b, k) == oracle(a, b, k)


# --- Exhaustive small grid (boundary sweep catches off-by-one bugs) ---------

@pytest.mark.parametrize("k", [0, 1, 2, 3, 4])
def test_small_grid_matches_oracle(k):
    for a in range(-3, 4):
        for b in range(-3, 6):
            got = subsequences(a, b, k)
            assert got == oracle(a, b, k), f"mismatch for a={a}, b={b}, k={k}"


# --- Count matches binomial coefficient -------------------------------------

@pytest.mark.parametrize(
    "a, b, k",
    [(0, 12, 6), (0, 10, 3), (3, 15, 4), (-6, 6, 5), (0, 8, 0), (0, 5, 7)],
)
def test_count_matches_binomial(a, b, k):
    n = max(b - a, 0)
    assert len(subsequences(a, b, k)) == math.comb(n, k)


# --- Structural properties --------------------------------------------------

@pytest.mark.parametrize("a, b, k", [(0, 9, 4), (-4, 5, 3), (1, 8, 2)])
def test_each_sequence_is_strictly_ascending(a, b, k):
    for seq in subsequences(a, b, k):
        assert all(x < y for x, y in zip(seq, seq[1:])), seq


@pytest.mark.parametrize("a, b, k", [(0, 9, 4), (-4, 5, 3), (1, 8, 2)])
def test_each_sequence_has_length_k(a, b, k):
    for seq in subsequences(a, b, k):
        assert len(seq) == k


@pytest.mark.parametrize("a, b, k", [(0, 9, 4), (-4, 5, 3), (1, 8, 2)])
def test_elements_are_ints_within_half_open_range(a, b, k):
    for seq in subsequences(a, b, k):
        for x in seq:
            assert type(x) is int
            assert a <= x < b  # upper bound b is exclusive


@pytest.mark.parametrize("a, b, k", [(0, 9, 4), (-4, 5, 3), (1, 8, 2)])
def test_no_duplicate_sequences(a, b, k):
    result = subsequences(a, b, k)
    assert len(result) == len({tuple(s) for s in result})


@pytest.mark.parametrize("a, b, k", [(0, 9, 4), (-4, 5, 3), (1, 8, 2)])
def test_result_is_in_lexicographic_order(a, b, k):
    result = subsequences(a, b, k)
    assert result == sorted(result)


def test_upper_bound_is_exclusive():
    # b itself must never appear, and b-1 must appear when k == 1.
    assert subsequences(0, 3, 1) == [[0], [1], [2]]
    assert all(3 not in seq for seq in subsequences(0, 3, 2))


def test_lower_bound_is_inclusive():
    # a itself must appear as the first element of some sequence.
    assert subsequences(4, 7, 1)[0] == [4]
    assert any(seq[0] == 4 for seq in subsequences(4, 9, 3))


# --- Return value hygiene ---------------------------------------------------

def test_returns_a_list_of_lists():
    result = subsequences(0, 5, 2)
    assert isinstance(result, list)
    assert all(isinstance(seq, list) for seq in result)


def test_repeated_calls_are_independent():
    # Mutating a previous result must not affect later calls.
    first = subsequences(1, 5, 3)
    first.append([99])
    first[0].append(99)
    second = subsequences(1, 5, 3)
    assert second == [
        [1, 2, 3],
        [1, 2, 4],
        [1, 3, 4],
        [2, 3, 4],
    ]


# --- Error conditions -------------------------------------------------------

def test_float_upper_bound_raises_type_error():
    with pytest.raises(TypeError):
        subsequences(0, 5.0, 1)


def test_float_k_raises_type_error():
    with pytest.raises(TypeError):
        subsequences(0, 5, 1.0)


def test_none_upper_bound_raises_type_error():
    with pytest.raises(TypeError):
        subsequences(0, None, 1)


def test_string_k_raises_type_error():
    with pytest.raises(TypeError):
        subsequences(0, 5, "2")
