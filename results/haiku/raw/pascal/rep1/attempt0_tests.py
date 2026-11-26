import math

import pytest

from pascal import pascal


# --- Spec example and small known outputs ---

def test_spec_example_n5():
    assert pascal(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]


def test_n1_returns_only_first_row():
    assert pascal(1) == [[1]]


def test_n2():
    assert pascal(2) == [[1], [1, 1]]


def test_n3():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_n4():
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_n6_last_row():
    assert pascal(6)[5] == [1, 5, 10, 10, 5, 1]


def test_n10_last_row_exact():
    assert pascal(10)[9] == [1, 9, 36, 84, 126, 126, 84, 36, 9, 1]


def test_n10_full_exact():
    expected = [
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
    assert pascal(10) == expected


# --- Shape properties ---

@pytest.mark.parametrize("n", list(range(1, 31)))
def test_returns_exactly_n_rows(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", list(range(1, 31)))
def test_row_r_has_r_plus_1_elements(n):
    rows = pascal(n)
    for r, row in enumerate(rows):
        assert len(row) == r + 1


@pytest.mark.parametrize("n", list(range(1, 31)))
def test_every_row_starts_and_ends_with_one(n):
    for row in pascal(n):
        assert row[0] == 1
        assert row[-1] == 1


@pytest.mark.parametrize("n", list(range(1, 31)))
def test_rows_are_symmetric(n):
    for row in pascal(n):
        assert row == row[::-1]


# --- Value properties ---

@pytest.mark.parametrize("n", list(range(1, 31)))
def test_entries_match_binomial_coefficients(n):
    rows = pascal(n)
    for r, row in enumerate(rows):
        assert row == [math.comb(r, c) for c in range(r + 1)]


@pytest.mark.parametrize("n", list(range(1, 31)))
def test_row_r_sums_to_two_to_the_r(n):
    rows = pascal(n)
    for r, row in enumerate(rows):
        assert sum(row) == 2 ** r


@pytest.mark.parametrize("n", list(range(3, 31)))
def test_interior_entries_satisfy_pascal_recurrence(n):
    rows = pascal(n)
    for r in range(2, n):
        for c in range(1, r):
            assert rows[r][c] == rows[r - 1][c - 1] + rows[r - 1][c]


@pytest.mark.parametrize("n", list(range(1, 31)))
def test_all_entries_are_positive_ints(n):
    for row in pascal(n):
        for x in row:
            assert type(x) is int
            assert x >= 1


# --- Prefix / consistency ---

@pytest.mark.parametrize("n", [2, 3, 5, 8, 13, 20])
def test_prefix_property(n):
    big = pascal(n + 5)
    assert big[:n] == pascal(n)


def test_repeated_calls_are_equal():
    assert pascal(7) == pascal(7)


def test_calls_do_not_share_state():
    first = pascal(5)
    first[2].append(999)
    first.append([42])
    second = pascal(5)
    assert second == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]


def test_returned_rows_are_distinct_objects():
    rows = pascal(6)
    ids = {id(row) for row in rows}
    assert len(ids) == len(rows)


def test_mutating_one_row_does_not_affect_other_rows():
    rows = pascal(6)
    snapshot = [list(r) for r in rows]
    rows[4][0] = -1
    assert rows[5] == snapshot[5]
    assert rows[3] == snapshot[3]


# --- Return type ---

def test_returns_list():
    assert isinstance(pascal(4), list)


def test_each_row_is_list():
    for row in pascal(6):
        assert isinstance(row, list)


# --- Boundary and larger values ---

def test_row_boundary_middle_value_large():
    rows = pascal(50)
    assert rows[49][24] == math.comb(49, 24)


def test_last_entry_of_last_row_large():
    rows = pascal(40)
    assert rows[39][-1] == 1
    assert rows[39][19] == math.comb(39, 19)


@pytest.mark.parametrize("n", [100])
def test_large_n_length_and_edges(n):
    rows = pascal(n)
    assert len(rows) == n
    assert rows[-1][0] == 1
    assert rows[-1][-1] == 1
    assert rows[-1][1] == n - 1
