import pytest
from math import comb
from pascal import pascal


def test_example_five():
    assert pascal(5) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]


def test_one_row():
    assert pascal(1) == [[1]]


def test_two_rows():
    assert pascal(2) == [[1], [1, 1]]


def test_three_rows():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_six_rows_last():
    assert pascal(6)[-1] == [1, 5, 10, 10, 5, 1]


def test_seven_rows_last():
    assert pascal(7)[-1] == [1, 6, 15, 20, 15, 6, 1]


def test_eight_rows_last():
    assert pascal(8)[-1] == [1, 7, 21, 35, 35, 21, 7, 1]


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_length(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_row_lengths(n):
    assert [len(r) for r in pascal(n)] == list(range(1, n + 1))


@pytest.mark.parametrize("n", [1, 2, 5, 10, 25])
def test_matches_binomials(n):
    assert pascal(n) == [[comb(r, k) for k in range(r + 1)] for r in range(n)]


@pytest.mark.parametrize("n", [3, 8, 15])
def test_symmetry_and_edges(n):
    for row in pascal(n):
        assert row == row[::-1]
        assert row[0] == 1 and row[-1] == 1


@pytest.mark.parametrize("n", [2, 6, 12])
def test_row_sums_power_of_two(n):
    for i, row in enumerate(pascal(n)):
        assert sum(row) == 2 ** i


def test_prefix_property():
    assert pascal(10)[:6] == pascal(6)


def test_independent_calls():
    a = pascal(4)
    a[0].append(99)
    assert pascal(4)[0] == [1]


def test_large_row_value():
    assert pascal(31)[-1][15] == 155117520
