from itertools import permutations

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
    ],
)
def test_small_permutations(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        # Pivot at the first position
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([3, 5, 4, 2, 1], [4, 1, 2, 3, 5]),
        # Pivot at the second to last position
        ([4, 3, 1, 2], [4, 3, 2, 1]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),
        # Swap target is the last element
        ([1, 2, 5, 4, 3], [1, 3, 2, 4, 5]),
        # Swap target is in the middle of the suffix
        ([1, 5, 8, 4, 9, 7, 6, 3, 2], [1, 5, 8, 6, 2, 3, 4, 7, 9]),
        # Swap target is immediately after the pivot
        ([2, 5, 1], [5, 1, 2]),
    ],
)
def test_pivot_and_swap_positions(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([-3, -2, -1], [-3, -1, -2]),
        ([-1, -3, -2], [-1, -2, -3]),
        ([0, -5, 5], [0, 5, -5]),
        ([10, 40, 30, 20], [20, 10, 30, 40]),
        ([10**20, 10**30], [10**30, 10**20]),
        ([100, 7, 55, -8], [100, 55, -8, 7]),
    ],
)
def test_arbitrary_integer_values(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [3, 2, 4, 1],
        [1, 4, 3, 2],
    ],
)
def test_input_is_not_modified(perm):
    original = list(perm)
    next_permutation(perm)
    assert perm == original


def test_returns_new_list_object():
    perm = [1, 2, 3]
    result = next_permutation(perm)
    assert isinstance(result, list)
    assert result is not perm


# Inputs that violate the precondition have no pivot, so the outer loop
# runs to completion and the function returns None.
@pytest.mark.parametrize(
    "perm",
    [
        [],
        [7],
        [2, 1],
        [3, 2, 1],
        [9, 4, 0, -2, -11],
    ],
)
def test_no_next_permutation_returns_none(perm):
    original = list(perm)
    assert next_permutation(perm) is None
    assert perm == original


class _LessThanOnlyOnce:
    """Inconsistent ordering: the first '<' is True, all later ones False."""

    def __init__(self):
        self._answers = iter([True])

    def __lt__(self, other):
        return next(self._answers, False)


def test_inner_search_exhausted_with_inconsistent_ordering():
    # With ints, perm[i + 1] is always a valid swap target once a pivot is
    # found. Only an inconsistent comparison (outside the specification) can
    # exhaust the inner search and resume the outer one.
    first = _LessThanOnlyOnce()
    second = _LessThanOnlyOnce()
    perm = [first, second]
    assert next_permutation(perm) is None
    assert perm == [first, second]


@pytest.mark.parametrize("size", [2, 3, 4, 5, 6])
def test_matches_lexicographic_order_exhaustively(size):
    ordered = [list(p) for p in permutations(range(size))]
    for current, following in zip(ordered, ordered[1:]):
        assert next_permutation(current) == following


def test_repeated_calls_walk_all_permutations():
    current = [-4, 0, 3, 9]
    seen = [current]
    for _ in range(23):
        current = next_permutation(current)
        seen.append(current)
    assert seen == [list(p) for p in permutations([-4, 0, 3, 9])]
    assert next_permutation(current) is None


def test_long_ascending_list():
    perm = list(range(1000))
    expected = list(range(998)) + [999, 998]
    assert next_permutation(perm) == expected


def test_long_descending_suffix():
    perm = [0] + list(range(999, 0, -1))
    expected = [1, 0] + list(range(2, 1000))
    assert next_permutation(perm) == expected
