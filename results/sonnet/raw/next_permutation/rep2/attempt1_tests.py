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
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        ([1, 3, 4, 2], [1, 4, 2, 3]),
        ([4, 1, 3, 2], [4, 2, 1, 3]),
        ([0, 1], [1, 0]),
        ([-3, -1, -2], [-2, -3, -1][:0] + [-3, -2, -1]),
        ([5, 1, 4, 3, 2], [5, 2, 1, 3, 4]),
        ([1, 5, 8, 7, 6, 3], [1, 6, 3, 5, 7, 8]),
        ([10, 20, 30], [10, 30, 20]),
    ],
)
def test_known_cases(perm, expected):
    assert next_permutation(perm) == expected


def test_single_pivot_choose_smallest_larger_suffix_element():
    assert next_permutation([4, 9, 7, 6, 5]) == [5, 4, 6, 7, 9]


def test_swap_with_rightmost_larger_not_last_element():
    # suffix after pivot 2 is [6, 5, 1]; smallest larger than 2 is 5 (not last)
    assert next_permutation([1, 2, 6, 5, 1][:0] + [2, 6, 5, 1]) == [5, 1, 2, 6]


def test_does_not_mutate_input():
    p = [3, 2, 4, 1]
    next_permutation(p)
    assert p == [3, 2, 4, 1]


def test_returns_new_list():
    p = [1, 2, 3]
    r = next_permutation(p)
    assert isinstance(r, list)
    assert r is not p


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_full_sequence_matches_itertools(n):
    perms = [list(p) for p in itertools.permutations(range(n))]
    for a, b in zip(perms, perms[1:]):
        assert next_permutation(a) == b


def test_non_contiguous_values_sequence():
    vals = [-5, 0, 7, 100]
    perms = [list(p) for p in itertools.permutations(vals)]
    for a, b in zip(perms, perms[1:]):
        assert next_permutation(a) == b


def test_long_list_only_last_changes():
    p = list(range(50))
    expected = list(range(48)) + [49, 48]
    assert next_permutation(p) == expected


def test_long_list_pivot_at_front():
    p = [0] + list(range(50, 0, -1))
    expected = [1] + sorted(set(range(0, 51)) - {1})
    assert next_permutation(p) == expected


def test_result_is_permutation_and_greater():
    p = [2, 5, 1, 4, 3]
    r = next_permutation(p)
    assert sorted(r) == sorted(p)
    assert r > p


# Precondition-violating inputs: the implementation falls through and returns None.
@pytest.mark.parametrize(
    "perm",
    [[], [1], [2, 1], [3, 2, 1], [4, 3, 2, 1], [9, 5, 0, -3]],
)
def test_reverse_sorted_or_trivial_returns_none(perm):
    assert next_permutation(perm) is None


def test_reverse_sorted_input_not_mutated():
    p = [3, 2, 1]
    next_permutation(p)
    assert p == [3, 2, 1]
