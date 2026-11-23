import pytest
from math import comb
from pascal import pascal


def test_one_row():
    assert pascal(1) == [[1]]


def test_two_rows():
    assert pascal(2) == [[1], [1, 1]]


def test_three_rows():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_example_five():
    assert pascal(5) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]


def test_six_rows_last():
    assert pascal(6)[5] == [1, 5, 10, 10, 5, 1]


def test_seven_rows_last():
    assert pascal(7)[6] == [1, 6, 15, 20, 15, 6, 1]


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8, 10, 15, 25])
def test_length(n):
    res = pascal(n)
    assert len(res) == n
    for i, row in enumerate(res):
        assert len(row) == i + 1


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_matches_binomials(n):
    assert pascal(n) == [[comb(r, k) for k in range(r + 1)] for r in range(n)]


@pytest.mark.parametrize("n", [3, 7, 12])
def test_symmetry_and_edges(n):
    for row in pascal(n):
        assert row == row[::-1]
        assert row[0] == 1 and row[-1] == 1


@pytest.mark.parametrize("n", [2, 6, 11])
def test_row_sums_powers_of_two(n):
    for i, row in enumerate(pascal(n)):
        assert sum(row) == 2 ** i


def test_recurrence():
    res = pascal(12)
    for r in range(2, 12):
        for c in range(1, r):
            assert res[r][c] == res[r - 1][c - 1] + res[r - 1][c]


def test_prefix_property():
    assert pascal(10)[:6] == pascal(6)


def test_independent_calls_and_rows():
    a = pascal(4)
    b = pascal(4)
    assert a == b
    a[0].append(9)
    assert pascal(4)[0] == [1]


def test_returns_lists():
    res = pascal(4)
    assert isinstance(res, list)
    assert all(isinstance(r, list) for r in res)


def test_large_values():
    assert pascal(31)[30][15] == 155117520
