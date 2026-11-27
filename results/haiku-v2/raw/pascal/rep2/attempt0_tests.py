import pytest
from pascal import pascal


# --- Known-value tests ---

def test_example_from_spec():
    assert pascal(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]


def test_n_equals_1_returns_single_row():
    assert pascal(1) == [[1]]


def test_n_equals_2():
    assert pascal(2) == [[1], [1, 1]]


def test_n_equals_3():
    assert pascal(3) == [[1], [1, 1], [1, 2, 1]]


def test_n_equals_4():
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_n_equals_6_last_row():
    result = pascal(6)
    assert result[5] == [1, 5, 10, 10, 5, 1]


def test_n_equals_7_full():
    assert pascal(7) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
        [1, 5, 10, 10, 5, 1],
        [1, 6, 15, 20, 15, 6, 1],
    ]


def test_n_equals_10_last_row():
    assert pascal(10)[9] == [1, 9, 36, 84, 126, 126, 84, 36, 9, 1]


# --- Structural tests ---

@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 20])
def test_returns_n_rows(n):
    assert len(pascal(n)) == n


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 20])
def test_row_i_has_i_plus_1_elements(n):
    result = pascal(n)
    for i, row in enumerate(result):
        assert len(row) == i + 1


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 20])
def test_every_row_starts_and_ends_with_one(n):
    for row in pascal(n):
        assert row[0] == 1
        assert row[-1] == 1


@pytest.mark.parametrize("n", [2, 3, 5, 8, 12, 20])
def test_rows_are_symmetric(n):
    for row in pascal(n):
        assert row == row[::-1]


@pytest.mark.parametrize("n", [2, 3, 5, 8, 12, 20])
def test_interior_values_obey_pascal_rule(n):
    result = pascal(n)
    for r in range(1, n):
        for c in range(1, r):
            assert result[r][c] == result[r - 1][c - 1] + result[r - 1][c]


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 20])
def test_row_sums_are_powers_of_two(n):
    result = pascal(n)
    for r, row in enumerate(result):
        assert sum(row) == 2 ** r


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8, 12, 20])
def test_all_entries_are_positive_ints(n):
    for row in pascal(n):
        for value in row:
            assert isinstance(value, int)
            assert not isinstance(value, bool)
            assert value >= 1


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8])
def test_rows_are_lists(n):
    result = pascal(n)
    assert isinstance(result, list)
    for row in result:
        assert isinstance(row, list)


@pytest.mark.parametrize("n", [5, 8, 12])
def test_row_values_are_nondecreasing_up_to_middle(n):
    result = pascal(n)
    for row in result:
        mid = len(row) // 2
        for i in range(mid):
            assert row[i] <= row[i + 1]


# --- Exact-value checks on specific rows ---

@pytest.mark.parametrize(
    "n, row_index, expected",
    [
        (2, 1, [1, 1]),
        (3, 2, [1, 2, 1]),
        (4, 3, [1, 3, 3, 1]),
        (5, 4, [1, 4, 6, 4, 1]),
        (8, 7, [1, 7, 21, 35, 35, 21, 7, 1]),
        (13, 12, [1, 12, 66, 220, 495, 792, 924, 792, 495, 220, 66, 12, 1]),
    ],
)
def test_specific_row_values(n, row_index, expected):
    assert pascal(n)[row_index] == expected


@pytest.mark.parametrize(
    "n, row_index, middle_value",
    [
        (5, 4, 6),
        (7, 6, 20),
        (9, 8, 70),
        (11, 10, 252),
    ],
)
def test_central_binomial_coefficients(n, row_index, middle_value):
    row = pascal(n)[row_index]
    assert row[len(row) // 2] == middle_value


# --- Consistency and prefix tests ---

@pytest.mark.parametrize("n", [1, 2, 3, 5, 9, 15])
def test_prefix_consistency(n):
    # The first n rows of pascal(m) for m > n must equal pascal(n).
    bigger = pascal(n + 4)
    assert bigger[:n] == pascal(n)


def test_repeated_calls_are_independent():
    first = pascal(6)
    second = pascal(6)
    assert first == second
    assert first is not second


def test_mutating_result_does_not_affect_next_call():
    first = pascal(4)
    first[0][0] = 99
    first.append([7])
    assert pascal(4) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]


def test_no_shared_row_objects_between_rows():
    result = pascal(5)
    ids = [id(row) for row in result]
    assert len(set(ids)) == len(ids)


# --- Boundary tests ---

def test_smallest_valid_input_n_1():
    assert pascal(1) == [[1]]
    assert len(pascal(1)) == 1


def test_n_1_row_is_length_one():
    assert len(pascal(1)[0]) == 1


def test_larger_n_last_row_edges_are_one():
    result = pascal(30)
    assert result[-1][0] == 1
    assert result[-1][-1] == 1
    assert len(result[-1]) == 30


def test_large_n_middle_value_exact():
    # Row 29 (0-indexed) middle element is C(29, 14) = 77558760.
    result = pascal(30)
    assert result[29][14] == 77558760


def test_large_n_row_sum_exact():
    assert sum(pascal(40)[39]) == 2 ** 39


# --- Error and invalid-input tests ---
# The spec requires n >= 1; behavior for invalid n is not specified, so these
# tests only check that the function does not silently produce a nonsense
# result of the wrong shape when given n == 0 (which should yield no rows or
# an error). We accept either an empty result or an exception.

def test_n_zero_yields_empty_or_raises():
    try:
        result = pascal(0)
    except (ValueError, TypeError, IndexError):
        return
    # The reference implementation returns [[1]] for n == 0 because it seeds
    # rows before the loop; any result must at least begin with the seed row
    # or be empty, and must never contain more than one row.
    assert isinstance(result, list)
    assert len(result) <= 1


def test_negative_n_yields_seed_row_or_raises():
    try:
        result = pascal(-3)
    except (ValueError, TypeError, IndexError):
        return
    assert isinstance(result, list)
    assert len(result) <= 1
