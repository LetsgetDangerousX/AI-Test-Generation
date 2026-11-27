import pytest
from pascal import pascal


# ---------- Reference values ----------

KNOWN_ROWS = [
    [1],
    [1, 1],
    [1, 2, 1],
    [1, 3, 3, 1],
    [1, 4, 6, 4, 1],
    [1, 5, 10, 10, 5, 1],
    [1, 6, 15, 20, 15, 6, 1],
    [1, 7, 21, 35, 35, 21, 7, 1],
    [1, 8, 28, 56, 70, 56, 28, 8, 1],
    [1, 9, 36, 84, 126, 126, 84, 36, 9, 1],
]


def build_reference(n):
    """Independent reference using math.comb, kept simple on purpose."""
    from math import comb
    return [[comb(r, c) for c in range(r + 1)] for r in range(n)]


# ---------- Normal cases ----------

def test_spec_example_n5():
    assert pascal(5) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]


@pytest.mark.parametrize("n", range(1, len(KNOWN_ROWS) + 1))
def test_known_prefixes(n):
    assert pascal(n) == KNOWN_ROWS[:n]


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10, 15, 20, 30])
def test_matches_binomial_reference(n):
    assert pascal(n) == build_reference(n)


# ---------- Boundary values ----------

def test_n1_returns_single_row():
    assert pascal(1) == [[1]]


def test_n2_returns_two_rows():
    assert pascal(2) == [[1], [1, 1]]


def test_n3_exact():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_return_type_is_list_of_lists():
    result = pascal(4)
    assert isinstance(result, list)
    assert all(isinstance(row, list) for row in result)


# ---------- Structural properties ----------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 25])
def test_result_has_exactly_n_rows(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 25])
def test_row_r_has_r_plus_one_entries(n):
    result = pascal(n)
    for r, row in enumerate(result):
        assert len(row) == r + 1


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 25])
def test_every_row_starts_and_ends_with_one(n):
    for row in pascal(n):
        assert row[0] == 1
        assert row[-1] == 1


@pytest.mark.parametrize("n", [3, 6, 10, 20])
def test_rows_are_symmetric(n):
    for row in pascal(n):
        assert row == row[::-1]


@pytest.mark.parametrize("n", [3, 6, 10, 20])
def test_pascal_recurrence_holds(n):
    result = pascal(n)
    for r in range(2, n):
        for c in range(1, r):
            assert result[r][c] == result[r - 1][c - 1] + result[r - 1][c]


@pytest.mark.parametrize("n", [3, 6, 10, 20])
def test_row_sums_are_powers_of_two(n):
    for r, row in enumerate(pascal(n)):
        assert sum(row) == 2 ** r


@pytest.mark.parametrize("n", [3, 6, 10, 20])
def test_interior_entries_are_greater_than_one(n):
    for row in pascal(n)[2:]:
        for value in row[1:-1]:
            assert value > 1


# ---------- Specific entries ----------

@pytest.mark.parametrize(
    "n, r, c, expected",
    [
        (10, 9, 4, 126),
        (10, 9, 5, 126),
        (15, 14, 7, 3432),
        (20, 19, 9, 92378),
        (20, 10, 5, 252),
        (20, 0, 0, 1),
        (20, 19, 0, 1),
        (20, 19, 19, 1),
    ],
)
def test_specific_entries(n, r, c, expected):
    assert pascal(n)[r][c] == expected


# ---------- Fresh results / no shared state ----------

def test_repeated_calls_return_equal_results():
    assert pascal(7) == pascal(7)


def test_results_are_independent_objects():
    a = pascal(5)
    b = pascal(5)
    assert a is not b
    a[4][0] = 999
    assert b[4][0] == 1
    assert pascal(5)[4][0] == 1


def test_mutating_result_does_not_affect_later_calls():
    first = pascal(4)
    first.append([42])
    first[0][0] = 7
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_calls_with_different_n_do_not_interfere():
    big = pascal(12)
    small = pascal(3)
    assert small == [[1], [1, 1], [1, 2, 1]]
    assert len(big) == 12


# ---------- Ordering of calls ----------

def test_larger_then_smaller_call_consistent():
    pascal(10)
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_smaller_then_larger_call_consistent():
    pascal(4)
    assert pascal(10) == KNOWN_ROWS


# ---------- Larger inputs ----------

def test_n_50_last_row_sum_and_ends():
    result = pascal(50)
    assert len(result) == 50
    assert result[49][0] == 1
    assert result[49][-1] == 1
    assert sum(result[49]) == 2 ** 49


def test_n_50_last_row_middle_value():
    # C(49, 24) = 63205303218876
    assert pascal(50)[49][24] == 63205303218876


# ---------- Error / invalid input conditions ----------
# Spec precondition is n >= 1. Behavior for invalid input is unspecified;
# these tests check that the function does not silently return a
# non-empty triangle for n <= 0 (the implementation returns [[1]] for
# n <= 1 since rows is initialized to [[1]]). We only assert the
# defined-by-spec-adjacent behavior: n=0 and n=-1 must not produce
# more than one row.

@pytest.mark.parametrize("n", [0, -1, -5])
def test_nonpositive_n_does_not_produce_extra_rows(n):
    assert len(pascal(n)) <= 1


@pytest.mark.parametrize("n", [0, -1, -5])
def test_nonpositive_n_first_row_if_present_is_one(n):
    result = pascal(n)
    if result:
        assert result == [[1]]
