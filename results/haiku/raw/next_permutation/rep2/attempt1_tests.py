import itertools

import pytest

from next_permutation import next_permutation


def _lex_permutations(values):
    """Oracle: all permutations of values in lexicographic order."""
    return [list(p) for p in itertools.permutations(sorted(values))]


# --- Spec example and hand-verified normal cases -----------------------------

def test_spec_example():
    assert next_permutation([3, 2, 4, 1]) == [3, 4, 1, 2]


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2], [2, 1]),
        ([1, 2, 3], [1, 3, 2]),
        ([1, 3, 2], [2, 1, 3]),
        ([2, 1, 3], [2, 3, 1]),
        ([2, 3, 1], [3, 1, 2]),
        ([3, 1, 2], [3, 2, 1]),
    ],
)
def test_small_known_transitions(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        # Pivot at index 1; suffix [4, 3] must be reversed after swap.
        ([1, 2, 4, 3], [1, 3, 2, 4]),
        # Pivot at index 0; suffix must be sorted ascending after swap.
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        # Pivot at index 3 of an 8-element list.
        ([1, 5, 8, 4, 7, 6, 3, 2], [1, 5, 8, 6, 2, 3, 4, 7]),
        # Pivot only at the very start, rest is descending.
        ([1, 9, 7, 5, 3], [3, 1, 5, 7, 9]),
        # Swap must use the rightmost element greater than the pivot in the
        # descending suffix (value 3), not the first one encountered (value 5).
        ([2, 5, 4, 3, 1], [3, 1, 2, 4, 5]),
    ],
)
def test_multi_step_suffix_handling(perm, expected):
    assert next_permutation(perm) == expected


# --- Minimal and boundary sizes ---------------------------------------------

def test_minimal_length_two():
    assert next_permutation([1, 2]) == [2, 1]


def test_minimal_length_two_negative_values():
    assert next_permutation([-5, -4]) == [-4, -5]


def test_length_three_pivot_at_front_only():
    # Only index 0 can be the pivot; suffix [3, 2] is descending.
    assert next_permutation([1, 3, 2]) == [2, 1, 3]


def test_last_element_is_swapped_when_it_is_the_only_larger_option():
    assert next_permutation([5, 1, 2]) == [5, 2, 1]


# --- Non-contiguous, negative, and large integers ---------------------------

@pytest.mark.parametrize(
    "perm, expected",
    [
        ([-3, 7, 10], [-3, 10, 7]),
        ([-3, 10, 7], [7, -3, 10]),
        ([7, -3, 10], [7, 10, -3]),
        ([7, 10, -3], [10, -3, 7]),
        ([10, -3, 7], [10, 7, -3]),
    ],
)
def test_non_contiguous_values_follow_value_order(perm, expected):
    assert next_permutation(perm) == expected


def test_large_integers_compare_by_value():
    big = 2 ** 40
    assert next_permutation([0, big - 1, big]) == [0, big, big - 1]
    assert next_permutation([5, 1, big]) == [5, big, 1]


def test_negative_and_positive_mix_compare_correctly():
    assert next_permutation([-1, 0, 1]) == [-1, 1, 0]
    assert next_permutation([-2, 1, -1]) == [-1, -2, 1]


# --- Full lexicographic walks (oracle: itertools) ---------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_walk_full_lexicographic_sequence(n):
    perms = _lex_permutations(range(1, n + 1))
    current = perms[0]
    for expected in perms[1:]:
        current = next_permutation(current)
        assert current == expected


def test_walk_full_sequence_with_non_contiguous_values():
    values = [3, 9, -2, 14]
    perms = _lex_permutations(values)
    current = perms[0]
    for expected in perms[1:]:
        current = next_permutation(current)
        assert current == expected


def test_walk_from_arbitrary_start_matches_oracle():
    values = [4, 1, 3, 2]
    perms = _lex_permutations(values)
    start_index = 5
    current = list(perms[start_index])
    for expected in perms[start_index + 1:]:
        current = next_permutation(current)
        assert current == expected


def test_last_permutation_is_the_only_one_without_successor():
    # The final permutation of 1..4 is descending; the precondition forbids it,
    # so we only check that stepping from the second-to-last reaches it.
    perms = _lex_permutations([1, 2, 3, 4])
    assert next_permutation(perms[-2]) == perms[-1]


# --- Outer-loop exhaustion (no pivot exists) --------------------------------
# These inputs violate the precondition (they are sorted in reverse order).
# The current implementation falls off the end of the outer loop and returns
# None. These tests pin that behavior so the outer loop's exit path is covered.

@pytest.mark.parametrize(
    "perm",
    [
        [],
        [1],
        [2, 1],
        [3, 2, 1],
        [5, 4, 3, 2, 1],
        [9, -1, -7],
    ],
)
def test_descending_input_falls_through_and_returns_none(perm):
    assert next_permutation(perm) is None


# --- Inner-loop exhaustion (pivot found but no larger element located) ------
# The pivot test at line 4 and the search at line 6 use the same comparison
# on the element at i+1, so with a well-behaved ordering the inner loop always
# finds a match. A comparator that answers True only on its first call makes
# the inner search fail, which exercises the inner-loop exit path and then the
# outer-loop exit path.

class _OneShotLess:
    """Comparator whose __lt__ returns True only on the very first call."""

    def __init__(self, value, state):
        self.value = value
        self.state = state

    def __lt__(self, other):
        self.state["calls"] += 1
        return self.state["calls"] == 1


def test_inner_search_exhaustion_falls_through_to_none():
    state = {"calls": 0}
    perm = [_OneShotLess(1, state), _OneShotLess(2, state)]
    assert next_permutation(perm) is None
    # Exactly two comparisons: the pivot test (True) and the failed search (False).
    assert state["calls"] == 2


def test_inner_search_exhaustion_with_longer_input_returns_none():
    state = {"calls": 0}
    perm = [_OneShotLess(v, state) for v in (1, 2, 3)]
    assert next_permutation(perm) is None


# --- Output properties -------------------------------------------------------

@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [10, -3, 7],
        [0, 2 ** 40 - 1, 2 ** 40],
    ],
)
def test_input_list_is_not_mutated(perm):
    original = list(perm)
    next_permutation(perm)
    assert perm == original


@pytest.mark.parametrize("perm", [[1, 2, 3], [3, 2, 4, 1], [-3, 7, 10]])
def test_returns_new_list_object(perm):
    result = next_permutation(perm)
    assert isinstance(result, list)
    assert result is not perm


@pytest.mark.parametrize("perm", [[1, 2, 3], [3, 2, 4, 1], [-3, 7, 10, 2]])
def test_result_is_rearrangement_of_input(perm):
    result = next_permutation(perm)
    assert len(result) == len(perm)
    assert sorted(result) == sorted(perm)


@pytest.mark.parametrize("perm", [[1, 2, 3], [3, 2, 4, 1], [1, 5, 8, 4, 7, 6, 3, 2]])
def test_result_differs_from_input(perm):
    assert next_permutation(perm) != perm


def test_result_is_strictly_greater_than_input():
    perm = [2, 4, 1, 3]
    result = next_permutation(perm)
    assert result > perm


def test_repeated_calls_are_deterministic():
    perm = [1, 5, 8, 4, 7, 6, 3, 2]
    assert next_permutation(perm) == next_permutation(perm)
