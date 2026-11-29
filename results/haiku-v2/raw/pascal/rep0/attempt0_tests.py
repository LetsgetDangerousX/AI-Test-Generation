import pytest
from pascal import pascal


# --- Known-value tests ---

def test_example_from_spec():
    assert pascal(5) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]


def test_n_equals_one_returns_single_row():
    assert pascal(1) == [[1]]


def test_n_equals_two():
    assert pascal(2) == [[1], [1, 1]]


def test_n_equals_three():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_n_equals_four():
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_n_equals_six():
    assert pascal(6) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
        [1, 5, 10, 10, 5, 1],
    ]


def test_n_equals_seven_last_row():
    result = pascal(7)
    assert result[6] == [1, 6, 15, 20, 15, 6, 1]


def test_n_equals_ten_last_row():
    result = pascal(10)
    assert result[9] == [1, 9, 36, 84, 126, 126, 84, 36, 9, 1]


# --- Structural tests ---

@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10, 20])
def test_returns_list_of_n_rows(n):
    result = pascal(n)
    assert isinstance(result, list)
    assert len(result) == n


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 10, 20])
def test_row_i_has_i_plus_one_elements(n):
    result = pascal(n)
    for i, row in enumerate(result):
        assert len(row) == i + 1


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_every_row_is_list(n):
    for row in pascal(n):
        assert isinstance(row, list)


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_every_row_starts_and_ends_with_one(n):
    for row in pascal(n):
        assert row[0] == 1
        assert row[-1] == 1


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_rows_are_symmetric(n):
    for row in pascal(n):
        assert row == list(reversed(row))


@pytest.mark.parametrize("n", [2, 3, 5, 10, 20])
def test_interior_elements_are_sum_of_two_above(n):
    result = pascal(n)
    for r in range(1, n):
        for c in range(1, r):
            assert result[r][c] == result[r - 1][c - 1] + result[r - 1][c]


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_row_sums_are_powers_of_two(n):
    result = pascal(n)
    for r, row in enumerate(result):
        assert sum(row) == 2 ** r


@pytest.mark.parametrize("n", [1, 2, 3, 5, 10, 20])
def test_all_elements_positive_integers(n):
    for row in pascal(n):
        for x in row:
            assert isinstance(x, int)
            assert x >= 1


# --- Second element of each row equals row index ---

@pytest.mark.parametrize("n", [2, 5, 10, 20])
def test_second_element_equals_row_index(n):
    result = pascal(n)
    for r in range(1, n):
        assert result[r][1] == r


# --- Known central binomial coefficients ---

@pytest.mark.parametrize(
    "n, row_index, expected_middle",
    [
        (3, 2, 2),
        (5, 4, 6),
        (7, 6, 20),
        (9, 8, 70),
        (11, 10, 252),
        (13, 12, 924),
    ],
)
def test_central_binomial_values(n, row_index, expected_middle):
    result = pascal(n)
    row = result[row_index]
    assert row[len(row) // 2] == expected_middle


# --- Independence of calls (no shared mutable state) ---

def test_repeated_calls_return_equal_results():
    assert pascal(6) == pascal(6)


def test_calls_do_not_share_state():
    first = pascal(4)
    first[0][0] = 99
    second = pascal(4)
    assert second == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_returned_rows_are_distinct_objects():
    result = pascal(5)
    ids = {id(row) for row in result}
    assert len(ids) == len(result)


def test_mutating_result_does_not_affect_next_call():
    result = pascal(5)
    result[4].append(42)
    assert pascal(5)[4] == [1, 4, 6, 4, 1]


# --- Growth consistency: prefix property ---

@pytest.mark.parametrize("n", [2, 3, 5, 8, 12])
def test_prefix_of_larger_triangle_matches_smaller(n):
    small = pascal(n)
    large = pascal(n + 3)
    assert large[:n] == small


# --- Boundary and error conditions ---

@pytest.mark.parametrize("n", [0, -1, -5])
def test_non_positive_n_returns_list_or_raises(n):
    # Precondition is n >= 1. The implementation returns [[1]] for n <= 1
    # because the loop body never runs; this test only checks that the result
    # is still a well-formed list containing the first row, not an arbitrary value.
    result = pascal(n)
    assert isinstance(result, list)
    assert result == [[1]]


def test_n_one_is_minimum_valid_case():
    assert pascal(1) == [[1]]
    assert len(pascal(1)) == 1


def test_large_n_completes_and_is_correct_shape():
    result = pascal(60)
    assert len(result) == 60
    assert result[-1][0] == 1
    assert result[-1][-1] == 1
    assert sum(result[-1]) == 2 ** 59


def test_no_element_is_zero_for_valid_rows():
    for row in pascal(25):
        assert 0 not in row


def test_each_row_is_strictly_nondecreasing_up_to_middle():
    for row in pascal(15):
        half = (len(row) + 1) // 2
        for i in range(1, half):
            assert row[i] >= row[i - 1]
