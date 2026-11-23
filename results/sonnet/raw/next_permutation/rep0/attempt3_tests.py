import itertools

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
        ([1, 3, 4, 2], [1, 4, 2, 3]),
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        ([4, 1, 3, 2], [4, 2, 1, 3]),
        ([0, 1], [1, 0]),
        ([-3, -1, -2], [-2, -3, -1]),
        ([10, 20, 30], [10, 30, 20]),
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
        ([5, 1, 4, 3, 2], [5, 2, 1, 3, 4]),
        ([1, 2, 5, 4, 3], [1, 3, 2, 4, 5]),
        ([2, 1, 5, 4, 3], [2, 3, 1, 4, 5]),
        ([1, 5, 3, 4, 2], [1, 5, 4, 2, 3]),
    ],
)
def test_known_cases(perm, expected):
    assert next_permutation(perm) == expected


def test_pivot_swap_with_rightmost_larger():
    assert next_permutation([1, 5, 3, 4, 2]) == [1, 5, 4, 2, 3]
    assert next_permutation([2, 6, 5, 3, 1]) == [3, 1, 2, 5, 6]
    assert next_permutation([2, 9, 4, 8, 7]) == [2, 9, 7, 4, 8]


def test_swap_picks_smallest_larger_element():
    assert next_permutation([2, 5, 4, 3, 1]) == [3, 1, 2, 4, 5]
    assert next_permutation([3, 1, 5, 4, 2]) == [3, 2, 1, 4, 5]


def test_suffix_reversed_after_swap():
    assert next_permutation([1, 3, 5, 4, 2]) == [1, 4, 2, 3, 5]


def test_pivot_is_last_ascent_not_first():
    assert next_permutation([1, 2, 4, 3]) == [1, 3, 2, 4]
    assert next_permutation([3, 1, 2, 4]) == [3, 1, 4, 2]


def test_pivot_with_adjacent_successor_only():
    assert next_permutation([2, 3, 1]) == [3, 1, 2]
    assert next_permutation([5, 1, 2]) == [5, 2, 1]


def test_does_not_mutate_input():
    p = [3, 2, 4, 1]
    next_permutation(p)
    assert p == [3, 2, 4, 1]


def test_returns_new_list():
    p = [1, 2, 3]
    r = next_permutation(p)
    assert r is not p
    assert isinstance(r, list)


def test_result_same_length_and_elements():
    p = [4, 7, 1, 9, 3]
    r = next_permutation(p)
    assert len(r) == len(p)
    assert sorted(r) == sorted(p)
    assert r > p
    assert r == [4, 7, 3, 1, 9]


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_all_permutations_in_order(n):
    perms = [list(t) for t in itertools.permutations(range(n))]
    for a, b in zip(perms, perms[1:]):
        assert next_permutation(a) == b


def test_non_consecutive_values_all_perms():
    vals = [-5, 0, 7, 100]
    perms = [list(t) for t in itertools.permutations(sorted(vals))]
    for a, b in zip(perms, perms[1:]):
        assert next_permutation(a) == b


def test_longer_list():
    assert next_permutation([1, 2, 3, 4, 5, 6, 7, 8]) == [1, 2, 3, 4, 5, 6, 8, 7]
    assert next_permutation([8, 7, 6, 5, 4, 3, 1, 2]) == [8, 7, 6, 5, 4, 3, 2, 1]


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 1, 2], [1, 2, 1]),
        ([1, 2, 2], [2, 1, 2]),
        ([1, 3, 2, 2], [2, 1, 2, 3]),
    ],
)
def test_duplicates_behave_like_standard_algorithm(perm, expected):
    assert next_permutation(perm) == expected


def test_reverse_sorted_returns_none():
    assert next_permutation([3, 2, 1]) is None


def test_single_element_falls_through():
    assert next_permutation([1]) is None


def test_empty_falls_through():
    assert next_permutation([]) is None


class _Scripted:
    """Element whose '<' answers come from a fixed script (inconsistent ordering)."""

    def __init__(self, answers):
        self._answers = iter(answers)

    def __lt__(self, other):
        return next(self._answers)


def test_inner_loop_exhausted_without_match_returns_none():
    # First comparison (outer loop) says True, the inner-loop re-check says False,
    # so the inner loop finishes without a swap and the function falls through.
    perm = [_Scripted([True, False]), object()]
    assert next_permutation(perm) is None
