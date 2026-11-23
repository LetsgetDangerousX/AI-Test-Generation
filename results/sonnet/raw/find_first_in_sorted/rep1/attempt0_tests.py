import pytest
from find_first_in_sorted import find_first_in_sorted


def ref(arr, x):
    for i, v in enumerate(arr):
        if v == x:
            return i
    return -1


def test_example():
    assert find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5) == 2


def test_empty():
    assert find_first_in_sorted([], 1) == -1


def test_single_found():
    assert find_first_in_sorted([7], 7) == 0


def test_single_not_found():
    assert find_first_in_sorted([7], 8) == -1
    assert find_first_in_sorted([7], 6) == -1


def test_first_element():
    assert find_first_in_sorted([1, 2, 3, 4, 5], 1) == 0


def test_last_element():
    assert find_first_in_sorted([1, 2, 3, 4, 5], 5) == 4


def test_middle_element():
    assert find_first_in_sorted([1, 2, 3, 4, 5], 3) == 2


def test_less_than_all():
    assert find_first_in_sorted([2, 3, 4], 1) == -1


def test_greater_than_all():
    assert find_first_in_sorted([2, 3, 4], 5) == -1


def test_missing_between():
    assert find_first_in_sorted([1, 3, 5, 7], 4) == -1


def test_all_same_found():
    assert find_first_in_sorted([5] * 10, 5) == 0


def test_all_same_not_found():
    assert find_first_in_sorted([5] * 10, 4) == -1
    assert find_first_in_sorted([5] * 10, 6) == -1


def test_duplicates_at_start():
    assert find_first_in_sorted([1, 1, 1, 2, 3], 1) == 0


def test_duplicates_at_end():
    assert find_first_in_sorted([1, 2, 3, 3, 3], 3) == 2


def test_two_elements_dup():
    assert find_first_in_sorted([4, 4], 4) == 0


def test_two_elements():
    assert find_first_in_sorted([4, 5], 5) == 1
    assert find_first_in_sorted([4, 5], 4) == 0


def test_negatives():
    arr = [-10, -5, -5, -1, 0, 3]
    assert find_first_in_sorted(arr, -5) == 1
    assert find_first_in_sorted(arr, -10) == 0
    assert find_first_in_sorted(arr, 0) == 4
    assert find_first_in_sorted(arr, -2) == -1


def test_does_not_mutate():
    arr = [1, 2, 2, 3]
    find_first_in_sorted(arr, 2)
    assert arr == [1, 2, 2, 3]


@pytest.mark.parametrize("n", range(0, 13))
def test_exhaustive_runs(n):
    # all sorted arrays with values in 0..3 of length n (limited)
    import itertools
    for combo in itertools.combinations_with_replacement(range(4), n):
        arr = list(combo)
        for x in range(-1, 5):
            assert find_first_in_sorted(arr, x) == ref(arr, x), (arr, x)


@pytest.mark.parametrize("k", [1, 2, 3, 4, 5, 6, 7, 8, 9])
def test_run_position(k):
    arr = [0] * k + [1] * 5 + [2] * (10 - k)
    assert find_first_in_sorted(arr, 1) == k
    assert find_first_in_sorted(arr, 0) == 0
    assert find_first_in_sorted(arr, 2) == k + 5


def test_large():
    arr = list(range(0, 2000, 2))
    for i in (0, 1, 499, 999):
        assert find_first_in_sorted(arr, arr[i]) == i
    assert find_first_in_sorted(arr, 3) == -1
    assert find_first_in_sorted(arr, 2000) == -1
