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
        ([1, 5, 0], [5, 0, 1]),
        ([2, 5, 1, 0], [5, 0, 1, 2]),
        ([7, 2, 9, 1, 0], [7, 9, 0, 1, 2]),
    ],
)
def test_only_element_after_pivot_is_larger(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([-3, -2, -1], [-3, -1, -2]),
        ([-1, 0, -5], [0, -5, -1]),
        ([10, 40, 30, 20], [20, 10, 30, 40]),
        ([-100, 100], [100, -100]),
        ([0, 10**20, 10**19], [10**19, 0, 10**20]),
    ],
)
def test_arbitrary_integer_values(perm, expected):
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


def test_tuple_input_returns_list():
    result = next_permutation((1, 3, 2))
    assert isinstance(result, list)
    assert result == [2, 1, 3]


# The inputs below violate the precondition. The specification does not define
# a result for them; these tests pin the current behavior (no next permutation,
# so None is returned).
@pytest.mark.parametrize(
    "perm",
    [
        [2, 1],
        [3, 2, 1],
        [100, -100],
        [5, 4, 3, 2, 1],
        [0, -1, -7, -20],
    ],
)
def test_reverse_sorted_input_returns_none(perm):
    assert next_permutation(perm) is None


@pytest.mark.parametrize("perm", [[], [0], [42], [-1]])
def test_input_shorter_than_two_returns_none(perm):
    assert next_permutation(perm) is None


def test_reverse_sorted_input_is_not_mutated():
    perm = [4, 3, 2, 1]
    next_permutation(perm)
    assert perm == [4, 3, 2, 1]


# White-box tests for the branch where the inner loop finds no successor.
# Consistently ordered integers can never reach it, so these use an int
# subclass whose "<" answers True once and False afterwards. This depends on
# the implementation's comparison order and is not part of the specification.
class _LessThanOnlyOnce(int):
    def __init__(self, value):
        super().__init__()
        self.calls = 0

    def __lt__(self, other):
        self.calls += 1
        return self.calls == 1


def test_inner_loop_without_match_falls_through_to_none():
    perm = [_LessThanOnlyOnce(1), 2]
    assert next_permutation(perm) is None


def test_inner_loop_without_match_continues_to_earlier_pivot():
    perm = [0, _LessThanOnlyOnce(2), 3]
    assert next_permutation(perm) == [3, 0, 2]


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
    assert next_permutation(current) is None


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
