import random
import pytest
from kth import kth


def test_single_element():
    assert kth([5], 0) == 5


def test_two_elements_k0():
    assert kth([2, 1], 0) == 1


def test_two_elements_k1():
    assert kth([2, 1], 1) == 2


def test_two_elements_pivot_smaller():
    assert kth([1, 2], 0) == 1
    assert kth([1, 2], 1) == 2


def test_sorted_all_k():
    arr = [1, 2, 3, 4, 5]
    for k in range(5):
        assert kth(arr, k) == k + 1


def test_reverse_sorted_all_k():
    arr = [5, 4, 3, 2, 1]
    for k in range(5):
        assert kth(arr, k) == k + 1


def test_pivot_is_median():
    arr = [3, 1, 5, 2, 4]
    assert [kth(arr, k) for k in range(5)] == [1, 2, 3, 4, 5]


def test_all_equal():
    arr = [7, 7, 7, 7]
    for k in range(4):
        assert kth(arr, k) == 7


def test_duplicates_of_pivot():
    arr = [3, 3, 1, 3, 5]
    assert [kth(arr, k) for k in range(5)] == [1, 3, 3, 3, 5]


def test_duplicates_nonpivot():
    arr = [4, 1, 1, 6, 6, 2]
    assert [kth(arr, k) for k in range(6)] == [1, 1, 2, 4, 6, 6]


def test_negative_numbers():
    arr = [0, -3, 5, -1, -3, 2]
    assert [kth(arr, k) for k in range(6)] == [-3, -3, -1, 0, 2, 5]


def test_pivot_min_with_dups():
    arr = [1, 1, 2, 3]
    assert [kth(arr, k) for k in range(4)] == [1, 1, 2, 3]


def test_pivot_max_with_dups():
    arr = [9, 9, 2, 3]
    assert [kth(arr, k) for k in range(4)] == [2, 3, 9, 9]


def test_does_not_mutate_input():
    arr = [5, 3, 1, 4]
    kth(arr, 2)
    assert arr == [5, 3, 1, 4]


def test_boundary_k_last():
    assert kth([10, 20, 5, 15], 3) == 20


def test_boundary_k_first():
    assert kth([10, 20, 5, 15], 0) == 5


def test_large_values():
    arr = [10**12, -10**12, 0]
    assert [kth(arr, k) for k in range(3)] == [-10**12, 0, 10**12]


def test_empty_raises():
    with pytest.raises(IndexError):
        kth([], 0)


@pytest.mark.parametrize("seed", range(20))
def test_random_matches_sorted(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 30)
    arr = [rng.randint(-10, 10) for _ in range(n)]
    s = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == s[k]
