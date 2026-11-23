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
        ([10, 30, 20], [20, 10, 30]),
        ([-1, -3, -2], [-1, -2, -3]),
        ([0, 5, -5], [5, -5, 0]),
    ],
)
def test_known_cases(perm, expected):
    assert next_permutation(perm) == expected


def test_swap_with_rightmost_larger_not_first_larger():
    assert next_permutation([1, 3, 5, 4, 2]) == [1, 4, 2, 3, 5]


def test_pivot_is_last_pair():
    assert next_permutation([5, 4, 3, 1, 2]) == [5, 4, 3, 2, 1]


def test_pivot_is_first_element():
    assert next_permutation([1, 5, 4, 3, 2]) == [2, 1, 3, 4, 5]


def test_tail_is_reversed_to_ascending():
    assert next_permutation([1, 2, 6, 5, 4, 3]) == [1, 3, 2, 4, 5, 6]


def test_returns_list():
    assert isinstance(next_permutation([1, 2, 3]), list)


def test_does_not_mutate_input():
    p = [3, 2, 4, 1]
    next_permutation(p)
    assert p == [3, 2, 4, 1]


def test_returns_new_object():
    p = [1, 2, 3]
    assert next_permutation(p) is not p


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_exhaustive_against_itertools(n):
    perms = list(itertools.permutations(range(n)))
    for cur, nxt in zip(perms, perms[1:]):
        assert next_permutation(list(cur)) == list(nxt)


def test_exhaustive_non_contiguous_values():
    vals = [-7, 0, 4, 100]
    perms = sorted(itertools.permutations(vals))
    for cur, nxt in zip(perms, perms[1:]):
        assert next_permutation(list(cur)) == list(nxt)


def test_result_is_permutation_of_input():
    p = [4, 1, 3, 2, 5]
    r = next_permutation(p)
    assert sorted(r) == sorted(p)
    assert r > p


def test_repeated_application_enumerates_all():
    p = [1, 2, 3, 4]
    seen = [tuple(p)]
    while p != [4, 3, 2, 1]:
        p = next_permutation(p)
        seen.append(tuple(p))
    assert seen == list(itertools.permutations([1, 2, 3, 4]))


def test_large_list():
    p = list(range(1000))
    expected = list(range(998)) + [999, 998]
    assert next_permutation(p) == expected


# Inputs violating the precondition: no pivot is found, loop exits, returns None.
@pytest.mark.parametrize(
    "perm",
    [
        [2, 1],
        [3, 2, 1],
        [4, 3, 2, 1],
        [100, 5, 0, -3],
        [1],
        [],
    ],
)
def test_no_next_permutation_returns_none(perm):
    assert next_permutation(perm) is None


def test_reverse_sorted_input_not_mutated():
    p = [3, 2, 1]
    next_permutation(p)
    assert p == [3, 2, 1]


def test_last_pair_ascending_at_end_only():
    assert next_permutation([9, 8, 7, 1, 2]) == [9, 8, 7, 2, 1]


def test_pivot_found_at_index_zero_after_full_scan():
    assert next_permutation([1, 3, 2]) == [2, 1, 3]
    assert next_permutation([2, 4, 3, 1]) == [3, 1, 2, 4]


def test_inconsistent_comparison_exhausts_inner_loop():
    # An element whose "<" is True on the first call and False afterwards:
    # the pivot is detected, but the inner search finds no larger element,
    # so the outer loop continues and the function ends returning None.
    class Flaky:
        def __init__(self):
            self.calls = 0

        def __lt__(self, other):
            self.calls += 1
            return self.calls == 1

    a, b = Flaky(), Flaky()
    assert next_permutation([a, b]) is None
    assert a.calls == 2
