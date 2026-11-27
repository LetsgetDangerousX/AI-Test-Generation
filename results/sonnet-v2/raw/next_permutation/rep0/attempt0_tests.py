import itertools
import random

import pytest

from next_permutation import next_permutation


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([3, 2, 4, 1], [3, 4, 1, 2]),
        ([1, 2], [2, 1]),
        ([1, 2, 3], [1, 3, 2]),
        ([1, 3, 2], [2, 1, 3]),
        ([2, 1, 3], [2, 3, 1]),
        ([2, 3, 1], [3, 1, 2]),
        ([3, 1, 2], [3, 2, 1]),
        ([1, 2, 3, 4], [1, 2, 4, 3]),
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        ([3, 4, 2, 1], [4, 1, 2, 3]),
        ([4, 3, 1, 2], [4, 3, 2, 1]),
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
        ([2, 6, 5, 4, 3, 1], [3, 1, 2, 4, 5, 6]),
        ([4, 1, 6, 5, 3, 2], [4, 2, 1, 3, 5, 6]),
        ([5, 1, 2, 3, 4], [5, 1, 2, 4, 3]),
    ],
)
def test_known_cases(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([-3, -2, -1], [-3, -1, -2]),
        ([-1, 0, -5], [0, -5, -1]),
        ([10, 40, 30, 20], [20, 10, 30, 40]),
        ([100, -100], None),
        ([-100, 100], [100, -100]),
        ([0, 10**20, 10**19], [10**19, 0, 10**20]),
    ],
)
def test_arbitrary_integer_values(perm, expected):
    if expected is None:
        # Reverse-sorted input violates the precondition; use its predecessor.
        assert next_permutation(perm[::-1]) == perm
    else:
        assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 5, 4, 3, 2],
    ],
)
def test_input_is_not_mutated(perm):
    original = list(perm)
    next_permutation(perm)
    assert perm == original


def test_returns_new_list_object():
    perm = [1, 3, 2]
    result = next_permutation(perm)
    assert isinstance(result, list)
    assert result is not perm


@pytest.mark.parametrize("size", [2, 3, 4, 5, 6])
def test_exhaustive_against_lexicographic_order(size):
    ordered = [list(p) for p in itertools.permutations(range(size))]
    for current, following in zip(ordered, ordered[1:]):
        assert next_permutation(list(current)) == following


def test_repeated_application_visits_every_permutation():
    current = [-7, 0, 4, 9]
    seen = [current]
    for _ in range(23):
        current = next_permutation(current)
        seen.append(current)
    assert seen == [list(p) for p in itertools.permutations([-7, 0, 4, 9])]


def test_long_ascending_input_swaps_last_two():
    perm = list(range(1000))
    expected = list(range(998)) + [999, 998]
    assert next_permutation(perm) == expected


def test_long_input_with_pivot_at_front():
    perm = [0] + list(range(999, 0, -1))
    expected = [1, 0] + list(range(2, 1000))
    assert next_permutation(perm) == expected


def test_seeded_random_inputs_match_itertools():
    rng = random.Random(12345)
    for _ in range(200):
        values = sorted(rng.sample(range(-50, 50), 6))
        ordered = list(itertools.permutations(values))
        index = rng.randrange(len(ordered) - 1)
        assert next_permutation(list(ordered[index])) == list(ordered[index + 1])
