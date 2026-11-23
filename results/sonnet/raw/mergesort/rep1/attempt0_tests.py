import random
import pytest
from mergesort import mergesort


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([5], [5]),
        ([1, 2], [1, 2]),
        ([2, 1], [1, 2]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 3, 1], [1, 2, 3]),
        ([2, 1, 3], [1, 2, 3]),
        ([1, 3, 2], [1, 2, 3]),
        ([3, 1, 2], [1, 2, 3]),
        ([1, 2, 3, 4], [1, 2, 3, 4]),
        ([4, 3, 2, 1], [1, 2, 3, 4]),
        ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]),
        ([2, 2, 2], [2, 2, 2]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([3, 1, 3, 1, 2, 2], [1, 1, 2, 2, 3, 3]),
        ([-1, -5, 3, 0], [-5, -1, 0, 3]),
        ([-3, -2, -1], [-3, -2, -1]),
        ([0, -1], [-1, 0]),
        ([10**12, -10**12, 0], [-10**12, 0, 10**12]),
        ([1, 1], [1, 1]),
        ([7, 7, 1], [1, 7, 7]),
        ([1, 7, 7], [1, 7, 7]),
        ([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], list(range(10))),
        ([1, 3, 5, 2, 4, 6], [1, 2, 3, 4, 5, 6]),
        ([4, 5, 6, 1, 2, 3], [1, 2, 3, 4, 5, 6]),
        ([1, 2, 3, 10, 11, 12, 4], [1, 2, 3, 4, 10, 11, 12]),
        ([5, 1, 4, 2, 3, 0, 6], [0, 1, 2, 3, 4, 5, 6]),
    ],
)
def test_sorted_exact(arr, expected):
    assert mergesort(list(arr)) == expected


def test_does_not_lose_or_add_elements_with_duplicates():
    arr = [5, 3, 5, 3, 5, 1, 1, 9, 9, 0]
    result = mergesort(list(arr))
    assert result == [0, 1, 1, 3, 3, 5, 5, 5, 9, 9]
    assert len(result) == len(arr)


def test_remaining_tail_from_left():
    # left has leftover after right exhausted
    assert mergesort([1, 5, 6, 7, 2]) == [1, 2, 5, 6, 7]


def test_remaining_tail_from_right():
    assert mergesort([3, 4, 1, 2, 9, 10]) == [1, 2, 3, 4, 9, 10]


def test_large_reversed():
    arr = list(range(500, 0, -1))
    assert mergesort(arr) == list(range(1, 501))


def test_large_sorted():
    arr = list(range(500))
    assert mergesort(arr) == list(range(500))


def test_random_seeded_matches_sorted():
    rng = random.Random(12345)
    for n in [3, 8, 17, 64, 101, 200]:
        arr = [rng.randint(-50, 50) for _ in range(n)]
        assert mergesort(list(arr)) == sorted(arr)


def test_random_seeded_many_small():
    rng = random.Random(7)
    for _ in range(200):
        n = rng.randint(0, 12)
        arr = [rng.randint(-5, 5) for _ in range(n)]
        assert mergesort(list(arr)) == sorted(arr)


def test_returns_list():
    assert isinstance(mergesort([2, 1]), list)


def test_input_not_mutated_for_multi_element():
    arr = [3, 1, 2, 5, 4]
    mergesort(arr)
    assert arr == [3, 1, 2, 5, 4]


def test_idempotent():
    arr = [4, 2, 9, 1, 1, 0]
    once = mergesort(list(arr))
    assert mergesort(list(once)) == once


def test_non_list_raises():
    with pytest.raises(TypeError):
        mergesort(None)


def test_mixed_types_raise():
    with pytest.raises(TypeError):
        mergesort([1, "a", 2])
