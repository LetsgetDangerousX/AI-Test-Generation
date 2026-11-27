import math

import pytest

from pascal import pascal


EXPECTED_TEN = [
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


def test_spec_example():
    assert pascal(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]


def test_one_row():
    assert pascal(1) == [[1]]


def test_two_rows():
    assert pascal(2) == [[1], [1, 1]]


def test_three_rows():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


@pytest.mark.parametrize("n", range(1, 11))
def test_first_n_rows_exact(n):
    assert pascal(n) == EXPECTED_TEN[:n]


@pytest.mark.parametrize("n", [1, 2, 3, 7, 20, 64])
def test_number_of_rows(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", [1, 2, 5, 25])
def test_row_lengths(n):
    assert [len(row) for row in pascal(n)] == list(range(1, n + 1))


@pytest.mark.parametrize("n", [1, 2, 10, 70])
def test_matches_binomial_coefficients(n):
    expected = [[math.comb(r, c) for c in range(r + 1)] for r in range(n)]
    assert pascal(n) == expected


def test_row_edges_are_one():
    for row in pascal(30):
        assert row[0] == 1
        assert row[-1] == 1


def test_rows_are_symmetric():
    for row in pascal(30):
        assert row == row[::-1]


def test_row_sums_are_powers_of_two():
    assert [sum(row) for row in pascal(20)] == [2 ** r for r in range(20)]


def test_large_values_are_exact_integers():
    last = pascal(101)[-1]
    assert last[50] == 100891344545564193334812497256
    assert all(type(value) is int for value in last)


def test_return_types_are_lists():
    result = pascal(6)
    assert type(result) is list
    assert all(type(row) is list for row in result)


def test_rows_are_distinct_objects():
    result = pascal(6)
    assert len({id(row) for row in result}) == 6


def test_mutating_result_does_not_affect_later_calls():
    first = pascal(4)
    first[0][0] = 99
    first[2].append(42)
    first.append([7])
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_smaller_call_after_larger_call():
    pascal(10)
    assert pascal(2) == [[1], [1, 1]]


@pytest.mark.parametrize("bad", [None, "3", 2.5, [3]])
def test_non_integer_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        pascal(bad)
