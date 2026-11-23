import pytest

from mergesort import mergesort


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([2, 1], [1, 2]),
        ([1, 2], [1, 2]),
        ([1, 1], [1, 1]),
        ([3, 1, 2], [1, 2, 3]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([5, 3, 8, 1, 9, 2], [1, 2, 3, 5, 8, 9]),
        ([4, 4, 4, 4], [4, 4, 4, 4]),
        ([3, 1, 3, 1, 2, 2], [1, 1, 2, 2, 3, 3]),
        ([-1, -5, 0, 3, -2], [-5, -2, -1, 0, 3]),
        ([0, 0, -1, 0], [-1, 0, 0, 0]),
        ([10**12, -10**12, 0], [-10**12, 0, 10**12]),
        ([2, 1, 4, 3, 6, 5, 8, 7], [1, 2, 3, 4, 5, 6, 7, 8]),
        ([1, 3, 2, 4, 5], [1, 2, 3, 4, 5]),
        ([5, 1, 4, 2, 3, 0, 6], [0, 1, 2, 3, 4, 5, 6]),
        ([1, 2, 3, 4, 0], [0, 1, 2, 3, 4]),
        ([9, 0, 1, 2, 3], [0, 1, 2, 3, 9]),
    ],
)
def test_sorted_output(arr, expected):
    assert mergesort(arr) == expected


def test_large_reverse():
    n = 500
    assert mergesort(list(range(n, 0, -1))) == list(range(1, n + 1))


def test_large_seeded_random_matches_sorted():
    import random

    rng = random.Random(12345)
    arr = [rng.randint(-100, 100) for _ in range(400)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("n", range(0, 18))
def test_all_lengths_reversed(n):
    arr = list(range(n))[::-1]
    assert mergesort(arr) == list(range(n))


@pytest.mark.parametrize("n", range(2, 12))
def test_all_lengths_with_duplicates(n):
    arr = [(i * 7) % 3 for i in range(n)]
    assert mergesort(arr) == sorted(arr)


def test_preserves_multiset():
    arr = [5, 3, 5, 1, 3, 5, 1]
    result = mergesort(arr)
    assert len(result) == len(arr)
    assert result == [1, 1, 3, 3, 5, 5, 5]


def test_does_not_mutate_input_multi():
    arr = [4, 2, 3, 1]
    mergesort(arr)
    assert arr == [4, 2, 3, 1]


def test_returns_list():
    assert isinstance(mergesort([2, 1]), list)


def test_none_raises():
    with pytest.raises(TypeError):
        mergesort(None)
