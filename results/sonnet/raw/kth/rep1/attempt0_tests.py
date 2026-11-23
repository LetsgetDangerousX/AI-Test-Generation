import random
import pytest
from kth import kth


def test_single_element():
    assert kth([5], 0) == 5


def test_two_elements_min():
    assert kth([2, 1], 0) == 1


def test_two_elements_max():
    assert kth([2, 1], 1) == 2


def test_pivot_is_min_first():
    assert kth([1, 5, 3, 2], 0) == 1


def test_pivot_is_max_first():
    assert kth([9, 1, 5, 3], 3) == 9


def test_pivot_middle():
    assert kth([5, 1, 9, 3, 7], 2) == 5


def test_duplicates_of_pivot_k_in_range():
    assert kth([3, 3, 3, 3], 0) == 3
    assert kth([3, 3, 3, 3], 1) == 3
    assert kth([3, 3, 3, 3], 3) == 3


def test_duplicates_mixed():
    arr = [2, 1, 2, 3, 2]
    assert [kth(arr, k) for k in range(5)] == [1, 2, 2, 2, 3]


def test_duplicates_nonpivot():
    arr = [4, 1, 1, 7, 7, 4, 1]
    assert [kth(arr, k) for k in range(7)] == sorted(arr)


def test_negative_numbers():
    arr = [0, -5, 3, -1, -5, 2]
    assert [kth(arr, k) for k in range(6)] == sorted(arr)


def test_sorted_input():
    arr = list(range(10))
    for k in range(10):
        assert kth(arr, k) == k


def test_reverse_sorted_input():
    arr = list(range(10, 0, -1))
    for k in range(10):
        assert kth(arr, k) == k + 1


def test_boundary_k_equals_num_less():
    # pivot 5, below has 2 elements; k=2 is the pivot
    assert kth([5, 1, 2, 8, 9], 2) == 5


def test_boundary_k_equals_num_lessoreq_minus_one():
    # pivot 5 twice: sorted [1,5,5,8,9]; k=2 -> 5, k=3 -> 8
    arr = [5, 1, 5, 8, 9]
    assert kth(arr, 1) == 5
    assert kth(arr, 2) == 5
    assert kth(arr, 3) == 8


def test_does_not_mutate_input():
    arr = [3, 1, 2]
    kth(arr, 1)
    assert arr == [3, 1, 2]


def test_random_against_sorted():
    rng = random.Random(12345)
    for _ in range(100):
        n = rng.randint(1, 20)
        arr = [rng.randint(-10, 10) for _ in range(n)]
        k = rng.randrange(n)
        assert kth(arr, k) == sorted(arr)[k]


def test_large_values():
    arr = [10**12, -10**12, 0, 10**12]
    assert [kth(arr, k) for k in range(4)] == [-10**12, 0, 10**12, 10**12]


def test_empty_raises():
    with pytest.raises(IndexError):
        kth([], 0)
