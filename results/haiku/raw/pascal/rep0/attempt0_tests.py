import pytest
from pascal import pascal


# ---------- Basic examples from the spec ----------

def test_spec_example_n5():
    assert pascal(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]


def test_n1_returns_single_row():
    assert pascal(1) == [[1]]


def test_n2_returns_two_rows():
    assert pascal(2) == [[1], [1, 1]]


def test_n3_returns_three_rows():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_n4_returns_four_rows():
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_n6_last_row():
    assert pascal(6)[5] == [1, 5, 10, 10, 5, 1]


def test_n7_full_output():
    assert pascal(7) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
        [1, 5, 10, 10, 5, 1],
        [1, 6, 15, 20, 15, 6, 1],
    ]


# ---------- Structural properties ----------

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 25, 50])
def test_returns_exactly_n_rows(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 25])
def test_row_i_has_i_plus_one_elements(n):
    result = pascal(n)
    for i, row in enumerate(result):
        assert len(row) == i + 1


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_rows_are_symmetric(n):
    for row in pascal(n):
        assert row == row[::-1]


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_every_row_starts_and_ends_with_one(n):
    for row in pascal(n):
        assert row[0] == 1
        assert row[-1] == 1


@pytest.mark.parametrize("n", [3, 5, 10, 20])
def test_interior_values_are_sum_of_two_above(n):
    result = pascal(n)
    for r in range(2, n):
        for c in range(1, r):
            assert result[r][c] == result[r - 1][c - 1] + result[r - 1][c]


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_row_sums_are_powers_of_two(n):
    result = pascal(n)
    for r, row in enumerate(result):
        assert sum(row) == 2 ** r


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_all_entries_are_positive_ints(n):
    for row in pascal(n):
        for value in row:
            assert isinstance(value, int)
            assert value >= 1


@pytest.mark.parametrize("n", [1, 2, 5, 10])
def test_result_is_list_of_lists(n):
    result = pascal(n)
    assert isinstance(result, list)
    for row in result:
        assert isinstance(row, list)


# ---------- Specific known entries ----------

@pytest.mark.parametrize(
    "n, row, col, expected",
    [
        (2, 1, 0, 1),
        (2, 1, 1, 1),
        (3, 2, 1, 2),
        (5, 4, 2, 6),
        (6, 5, 2, 10),
        (6, 5, 3, 10),
        (10, 9, 4, 126),
        (10, 9, 5, 126),
        (10, 5, 2, 10),
        (10, 7, 3, 35),
    ],
)
def test_specific_entries(n, row, col, expected):
    assert pascal(n)[row][col] == expected


def test_row_10_exact():
    assert pascal(11)[10] == [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1]


def test_row_12_middle_value():
    assert pascal(13)[12][6] == 924


def test_row_sums_large_n():
    result = pascal(30)
    assert sum(result[29]) == 2 ** 29


# ---------- Boundary and consistency ----------

def test_prefix_consistency():
    # The first k rows of pascal(n) must equal pascal(k) for k <= n.
    full = pascal(15)
    for k in range(1, 16):
        assert full[:k] == pascal(k)


def test_repeated_calls_are_independent():
    first = pascal(6)
    first[3][1] = 999
    second = pascal(6)
    assert second[3][1] == 3
    assert second == pascal(6)


def test_returned_rows_are_distinct_objects():
    result = pascal(5)
    ids = {id(row) for row in result}
    assert len(ids) == 5


def test_mutating_result_does_not_affect_next_call():
    result = pascal(4)
    result.append([42])
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_large_n_has_no_crash_and_correct_edges():
    result = pascal(100)
    assert len(result) == 100
    assert result[99][0] == 1
    assert result[99][-1] == 1
    assert result[99][1] == 99
    assert result[99][50] == result[99][49]


# ---------- Error and invalid-input behavior ----------
# The precondition is n >= 1. Behavior for invalid input is not specified,
# so these tests only check that the function does not silently return
# a wrong-shaped result for n == 0 (it returns [[1]] for n <= 1 under
# this implementation's structure, so we only assert the documented
# minimum case here rather than inventing a contract).

def test_minimum_valid_input_is_one():
    assert pascal(1) == [[1]]


@pytest.mark.parametrize("n", [1, 2, 3])
def test_small_n_returns_list_type(n):
    assert isinstance(pascal(n), list)
