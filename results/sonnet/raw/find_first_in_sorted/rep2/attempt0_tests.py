import pytest

from find_first_in_sorted import find_first_in_sorted


def ref(arr, x):
    for i, v in enumerate(arr):
        if v == x:
            return i
    return -1


def test_spec_example():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


def test_empty():
    assert find_first_in_sorted([], 1) == -1


def test_single_found():
    assert find_first_in_sorted([7], 7) == 0


def test_single_not_found():
    assert find_first_in_sorted([7], 8) == -1
    assert find_first_in_sorted([7], 6) == -1


@pytest.mark.parametrize("x,expected", [
    (1, 0), (2, 1), (3, 2), (4, 3), (5, 4), (0, -1), (6, -1),
])
def test_distinct(x, expected):
    assert find_first_in_sorted([1, 2, 3, 4, 5], x) == expected


def test_first_element_duplicates():
    assert find_first_in_sorted([1, 1, 1, 1], 1) == 0


def test_last_element_duplicates():
    assert find_first_in_sorted([1, 2, 3, 3, 3], 3) == 2


def test_duplicates_at_start():
    assert find_first_in_sorted([2, 2, 2, 3, 4], 2) == 0


def test_all_same_not_found():
    assert find_first_in_sorted([5, 5, 5], 4) == -1
    assert find_first_in_sorted([5, 5, 5], 6) == -1


def test_missing_in_middle():
    assert find_first_in_sorted([1, 3, 5, 7], 4) == -1
    assert find_first_in_sorted([1, 3, 5, 7], 2) == -1


def test_negatives():
    arr = [-5, -3, -3, -1, 0, 2]
    assert find_first_in_sorted(arr, -3) == 1
    assert find_first_in_sorted(arr, -5) == 0
    assert find_first_in_sorted(arr, 0) == 4
    assert find_first_in_sorted(arr, -4) == -1


def test_two_elements():
    assert find_first_in_sorted([1, 2], 1) == 0
    assert find_first_in_sorted([1, 2], 2) == 1
    assert find_first_in_sorted([2, 2], 2) == 0


@pytest.mark.parametrize("n", range(1, 12))
@pytest.mark.parametrize("start", [0, 1, 2, 3])
def test_run_positions(n, start):
    # run of 5s of length n beginning at index `start`
    arr = list(range(start)) + [5 + 0] * 0
    arr = [0] * start + [5] * n + [9] * 3
    assert find_first_in_sorted(arr, 5) == start


def test_exhaustive_small():
    import itertools
    for n in range(0, 7):
        for arr in itertools.combinations_with_replacement(range(4), n):
            arr = list(arr)
            for x in range(-1, 5):
                assert find_first_in_sorted(arr, x) == ref(arr, x), (arr, x)


def test_large():
    arr = [i // 3 for i in range(3000)]
    for x in (0, 1, 500, 999):
        assert find_first_in_sorted(arr, x) == x * 3
    assert find_first_in_sorted(arr, 1000) == -1
    assert find_first_in_sorted(arr, -1) == -1


def test_input_not_mutated():
    arr = [1, 2, 2, 3]
    find_first_in_sorted(arr, 2)
    assert arr == [1, 2, 2, 3]
