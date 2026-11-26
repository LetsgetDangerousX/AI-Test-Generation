import pytest
from pascal import pascal


# ---------- Known values ----------

def test_example_from_spec():
    assert pascal(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]


def test_n_one_returns_single_row():
    assert pascal(1) == [[1]]


def test_n_two():
    assert pascal(2) == [[1], [1, 1]]


def test_n_three():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_n_four():
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_n_six_last_row():
    result = pascal(6)
    assert result[5] == [1, 5, 10, 10, 5, 1]


def test_n_seven_full():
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

@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_returns_n_rows(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_row_i_has_i_plus_one_elements(n):
    result = pascal(n)
    for i, row in enumerate(result):
        assert len(row) == i + 1


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_rows_are_symmetric(n):
    for row in pascal(n):
        assert row == row[::-1]


@pytest.mark.parametrize("n", [1, 2, 5, 10, 20])
def test_edges_are_all_ones(n):
    for row in pascal(n):
        assert row[0] == 1
        assert row[-1] == 1


@pytest.mark.parametrize("n", [3, 5, 10, 20])
def test_interior_values_are_sum_of_above(n):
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
def test_all_values_are_positive_ints(n):
    for row in pascal(n):
        for value in row:
            assert isinstance(value, int)
            assert value >= 1


# ---------- Binomial coefficient checks ----------

@pytest.mark.parametrize(
    "r, c, expected",
    [
        (0, 0, 1),
        (1, 0, 1),
        (1, 1, 1),
        (4, 2, 6),
        (10, 5, 252),
        (15, 7, 6435),
        (19, 9, 92378),
    ],
)
def test_entry_matches_binomial_coefficient(r, c, expected):
    from math import comb
    result = pascal(20)
    assert result[r][c] == expected
    assert result[r][c] == comb(r, c)


def test_row_19_matches_comb_for_all_entries():
    from math import comb
    result = pascal(20)
    assert result[19] == [comb(19, k) for k in range(20)]


def test_large_row_matches_comb():
    from math import comb
    result = pascal(40)
    assert result[39] == [comb(39, k) for k in range(40)]


# ---------- Boundary and edge cases ----------

def test_first_row_is_always_one():
    assert pascal(1)[0] == [1]
    assert pascal(10)[0] == [1]


def test_second_row_is_always_one_one():
    assert pascal(2)[1] == [1, 1]
    assert pascal(10)[1] == [1, 1]


def test_returns_list_of_lists():
    result = pascal(5)
    assert isinstance(result, list)
    for row in result:
        assert isinstance(row, list)


def test_rows_are_distinct_objects():
    # Mutating one row must not affect another row.
    result = pascal(5)
    result[2][0] = 999
    assert result[1] == [1, 1]
    assert result[3] == [1, 3, 3, 1]
    assert result[4] == [1, 4, 6, 4, 1]


def test_calls_are_independent():
    first = pascal(4)
    first[0][0] = 42
    second = pascal(4)
    assert second == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_repeated_calls_are_deterministic():
    assert pascal(8) == pascal(8)


def test_output_is_prefix_consistent():
    # The first k rows of pascal(n) must equal pascal(k).
    full = pascal(12)
    for k in range(1, 13):
        assert full[:k] == pascal(k)


def test_no_row_contains_zero():
    for row in pascal(15):
        assert 0 not in row


def test_row_length_boundary_n_equals_30():
    result = pascal(30)
    assert len(result) == 30
    assert len(result[-1]) == 30
    assert result[-1][14] == 155117520  # C(29, 14)


# ---------- Error and invalid-input behaviour ----------

@pytest.mark.parametrize("n", [0, -1, -5])
def test_non_positive_n_returns_single_row_or_empty_behaviour(n):
    # Precondition is n >= 1. For n <= 0 the implementation still
    # returns the seed row [[1]] (the loop body never runs). Verify
    # that it does not crash and returns a list of lists.
    result = pascal(n)
    assert isinstance(result, list)
    assert result == [[1]]


def test_non_integer_n_raises_type_error():
    with pytest.raises(TypeError):
        pascal("5")


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        pascal(None)


def test_float_n_raises_type_error():
    with pytest.raises(TypeError):
        pascal(3.0)
