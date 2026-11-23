import pytest

from find_first_in_sorted import find_first_in_sorted


def test_spec_example():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


def test_empty():
    assert find_first_in_sorted([], 1) == -1


def test_single_found():
    assert find_first_in_sorted([7], 7) == 0


def test_single_not_found():
    assert find_first_in_sorted([7], 8) == -1
    assert find_first_in_sorted([7], 6) == -1


@pytest.mark.parametrize("x,expected", [(1, 0), (2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (7, 6)])
def test_all_unique_positions(x, expected):
    assert find_first_in_sorted([1, 2, 3, 4, 5, 6, 7], x) == expected


@pytest.mark.parametrize("x,expected", [(1, 0), (2, 1), (3, 2), (4, 3), (5, 4), (6, 5)])
def test_unique_even_length(x, expected):
    assert find_first_in_sorted([1, 2, 3, 4, 5, 6], x) == expected


@pytest.mark.parametrize("n", range(1, 12))
def test_all_equal(n):
    assert find_first_in_sorted([4] * n, 4) == 0
    assert find_first_in_sorted([4] * n, 3) == -1
    assert find_first_in_sorted([4] * n, 5) == -1


@pytest.mark.parametrize("n", range(1, 12))
def test_duplicates_at_end(n):
    arr = [1, 2] + [9] * n
    assert find_first_in_sorted(arr, 9) == 2


@pytest.mark.parametrize("n", range(1, 12))
def test_duplicates_at_start(n):
    arr = [1] * n + [2, 3]
    assert find_first_in_sorted(arr, 1) == 0
    assert find_first_in_sorted(arr, 2) == n
    assert find_first_in_sorted(arr, 3) == n + 1


def test_missing_between():
    assert find_first_in_sorted([1, 3, 5, 7], 4) == -1
    assert find_first_in_sorted([1, 3, 5, 7], 2) == -1


def test_missing_below_and_above():
    assert find_first_in_sorted([1, 3, 5, 7], 0) == -1
    assert find_first_in_sorted([1, 3, 5, 7], 8) == -1


def test_negative_values():
    arr = [-5, -3, -3, -3, 0, 2]
    assert find_first_in_sorted(arr, -3) == 1
    assert find_first_in_sorted(arr, -5) == 0
    assert find_first_in_sorted(arr, -4) == -1
    assert find_first_in_sorted(arr, 0) == 4


def test_two_elements():
    assert find_first_in_sorted([2, 2], 2) == 0
    assert find_first_in_sorted([1, 2], 2) == 1
    assert find_first_in_sorted([1, 2], 1) == 0
    assert find_first_in_sorted([1, 2], 3) == -1


def test_exhaustive_against_reference():
    import itertools
    for n in range(0, 8):
        for arr in itertools.combinations_with_replacement(range(4), n):
            lst = list(arr)
            for x in range(-1, 5):
                exp = lst.index(x) if x in lst else -1
                assert find_first_in_sorted(lst, x) == exp, (lst, x)


def test_large_with_duplicates():
    arr = [0] * 500 + [1] * 500 + [2] * 500
    assert find_first_in_sorted(arr, 0) == 0
    assert find_first_in_sorted(arr, 1) == 500
    assert find_first_in_sorted(arr, 2) == 1000
    assert find_first_in_sorted(arr, 3) == -1


def test_does_not_mutate():
    arr = [1, 2, 2, 3]
    find_first_in_sorted(arr, 2)
    assert arr == [1, 2, 2, 3]
