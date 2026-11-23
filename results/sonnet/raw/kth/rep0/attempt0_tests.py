import random
import pytest
from kth import kth


def test_single_element():
    assert kth([5], 0) == 5


def test_two_elements_min():
    assert kth([2, 1], 0) == 1


def test_two_elements_max():
    assert kth([2, 1], 1) == 2


def test_sorted_all_k():
    arr = [1, 2, 3, 4, 5]
    for k in range(5):
        assert kth(arr, k) == k + 1


def test_reverse_sorted_all_k():
    arr = [5, 4, 3, 2, 1]
    for k in range(5):
        assert kth(arr, k) == k + 1


def test_all_equal():
    arr = [7, 7, 7, 7]
    for k in range(4):
        assert kth(arr, k) == 7


def test_duplicates_all_k():
    arr = [3, 1, 3, 2, 3, 1, 2]
    s = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == s[k]


def test_pivot_is_min_with_duplicates():
    arr = [1, 3, 1, 2, 1]
    assert [kth(arr, k) for k in range(5)] == [1, 1, 1, 2, 3]


def test_pivot_is_max_with_duplicates():
    arr = [9, 3, 9, 2, 9]
    assert [kth(arr, k) for k in range(5)] == [2, 3, 9, 9, 9]


def test_negative_numbers():
    arr = [-3, 5, -10, 0, 2, -3]
    s = sorted(arr)
    for k in range(len(arr)):
        assert kth(arr, k) == s[k]


def test_pivot_in_middle_boundaries():
    arr = [5, 1, 9, 5, 3, 5, 8]
    # sorted: 1 3 5 5 5 8 9
    assert kth(arr, 1) == 3
    assert kth(arr, 2) == 5
    assert kth(arr, 4) == 5
    assert kth(arr, 5) == 8


def test_does_not_mutate_input():
    arr = [4, 2, 9, 1]
    kth(arr, 2)
    assert arr == [4, 2, 9, 1]


def test_large_values():
    arr = [10**18, -10**18, 0, 10**12]
    assert kth(arr, 0) == -10**18
    assert kth(arr, 3) == 10**18


@pytest.mark.parametrize("seed", range(20))
def test_random_against_sorted(seed):
    rng = random.Random(seed)
    n = rng.randint(1, 30)
    arr = [rng.randint(-10, 10) for _ in range(n)]
    s = sorted(arr)
    for k in range(n):
        assert kth(arr, k) == s[k]
