import random
import sys
from collections import Counter

import pytest

from mergesort import mergesort


EXPLICIT_CASES = [
    ([], []),
    ([7], [7]),
    ([-1], [-1]),
    ([0], [0]),
    ([1, 2], [1, 2]),
    ([2, 1], [1, 2]),
    ([2, 2], [2, 2]),
    ([3, 1, 2], [1, 2, 3]),
    ([1, 2, 3], [1, 2, 3]),
    ([3, 2, 1], [1, 2, 3]),
    ([5, 5, 5, 5], [5, 5, 5, 5]),
    ([0, -1, 1], [-1, 0, 1]),
    ([-3, -7, -1, -5], [-7, -5, -3, -1]),
    ([4, 1, 3, 1, 4], [1, 1, 3, 4, 4]),
    ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
    ([1, 1, 2, 2, 1, 1], [1, 1, 1, 1, 2, 2]),
    ([9, 1, 8, 2, 7, 3], [1, 2, 3, 7, 8, 9]),
    ([100, -100, 0], [-100, 0, 100]),
    ([0, 0, 0, -1], [-1, 0, 0, 0]),
    ([5, 4, 3, 2, 1, 0, -1], [-1, 0, 1, 2, 3, 4, 5]),
    # Left run exhausted first, so the right tail must be appended.
    ([2, 3, 1, 5], [1, 2, 3, 5]),
    # Right run exhausted first, so the left tail must be appended.
    ([1, 5, 2, 3], [1, 2, 3, 5]),
    # Tail-extension with duplicates at the boundary.
    ([3, 3, 1, 3], [1, 3, 3, 3]),
]


@pytest.mark.parametrize("arr, expected", EXPLICIT_CASES)
def test_explicit_cases_exact_output(arr, expected):
    assert mergesort(arr) == expected


@pytest.mark.parametrize("arr, expected", EXPLICIT_CASES)
def test_explicit_cases_return_list(arr, expected):
    assert isinstance(mergesort(arr), list)


@pytest.mark.parametrize("arr, expected", EXPLICIT_CASES)
def test_explicit_cases_preserve_multiset(arr, expected):
    assert Counter(mergesort(arr)) == Counter(arr)


@pytest.mark.parametrize("arr", [
    [],
    [1],
    [1, 2],
    [2, 1],
    [1, 2, 3, 4, 5],
    [5, 4, 3, 2, 1],
    [3, 3, 3],
    [-2, 4, -2, 4],
])
def test_input_not_mutated(arr):
    snapshot = list(arr)
    mergesort(arr)
    assert arr == snapshot


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_sorted_input_stays_sorted(n):
    arr = list(range(n))
    assert mergesort(arr) == arr


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_reverse_sorted_input(n):
    arr = list(range(n, 0, -1))
    assert mergesort(arr) == list(range(1, n + 1))


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33])
def test_all_equal_values(n):
    arr = [42] * n
    assert mergesort(arr) == [42] * n


@pytest.mark.parametrize("n", [2, 4, 8, 16, 32, 64, 128, 256])
def test_power_of_two_lengths(n):
    rng = random.Random(1000 + n)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("n", [3, 5, 7, 9, 11, 13, 21, 33, 99, 101])
def test_odd_length_lengths(n):
    rng = random.Random(2000 + n)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4, 5, 6, 7])
def test_random_small_lists_with_duplicates(seed):
    rng = random.Random(seed)
    for n in range(0, 25):
        arr = [rng.randint(-5, 5) for _ in range(n)]
        assert mergesort(arr) == sorted(arr)


@pytest.mark.parametrize("seed", [11, 12, 13])
def test_random_permutations(seed):
    rng = random.Random(seed)
    arr = list(range(300))
    rng.shuffle(arr)
    assert mergesort(arr) == list(range(300))


def test_large_random_list_matches_sorted():
    rng = random.Random(98765)
    arr = [rng.randint(-10**6, 10**6) for _ in range(3000)]
    assert mergesort(arr) == sorted(arr)


def test_large_list_multiset_preserved():
    rng = random.Random(4242)
    arr = [rng.randint(0, 20) for _ in range(2000)]
    result = mergesort(arr)
    assert Counter(result) == Counter(arr)
    assert result == sorted(arr)


def test_idempotent_on_sorted_output():
    rng = random.Random(55)
    arr = [rng.randint(-100, 100) for _ in range(200)]
    once = mergesort(arr)
    assert mergesort(once) == once
    assert once == sorted(arr)


@pytest.mark.parametrize("arr, expected", [
    ([sys.maxsize, -sys.maxsize - 1, 0], [-sys.maxsize - 1, 0, sys.maxsize]),
    ([sys.maxsize, sys.maxsize], [sys.maxsize, sys.maxsize]),
    ([-sys.maxsize - 1, -sys.maxsize - 1], [-sys.maxsize - 1, -sys.maxsize - 1]),
    ([10**30, -10**30, 1], [-10**30, 1, 10**30]),
])
def test_extreme_integer_boundaries(arr, expected):
    assert mergesort(arr) == expected


@pytest.mark.parametrize("arr", [None, 5, 3.5])
def test_non_sequence_input_raises_type_error(arr):
    with pytest.raises(TypeError):
        mergesort(arr)


def test_result_is_ascending_adjacent_pairs():
    rng = random.Random(777)
    arr = [rng.randint(-50, 50) for _ in range(500)]
    result = mergesort(arr)
    for a, b in zip(result, result[1:]):
        assert a <= b
