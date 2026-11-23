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
    assert pascal(6)[-1] == [1, 5, 10, 10, 5, 1]


def test_seventh_row():
    assert pascal(7)[6] == [1, 6, 15, 20, 15, 6, 1]


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8, 10, 15, 20])
def test_length(n):
    result = pascal(n)
    assert len(result) == n
    for i, row in enumerate(result):
        assert len(row) == i + 1


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_matches_binomial(n):
    result = pascal(n)
    expected = [[comb(r, k) for k in range(r + 1)] for r in range(n)]
    assert result == expected


@pytest.mark.parametrize("n", [3, 6, 10])
def test_symmetry_and_edges(n):
    for row in pascal(n):
        assert row == row[::-1]
        assert row[0] == 1 and row[-1] == 1


@pytest.mark.parametrize("n", [1, 4, 9, 12])
def test_row_sums_power_of_two(n):
    for i, row in enumerate(pascal(n)):
        assert sum(row) == 2 ** i


def test_prefix_consistency():
    big = pascal(10)
    assert pascal(6) == big[:6]


def test_rows_are_independent_lists():
    r = pascal(4)
    r[1].append(99)
    assert pascal(4)[1] == [1, 1]
    assert len({id(x) for x in r}) == 4


def test_large_values():
    assert pascal(31)[30][15] == comb(30, 15)
