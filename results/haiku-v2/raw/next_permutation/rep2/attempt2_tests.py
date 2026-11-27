import itertools
import random

import pytest

from next_permutation import next_permutation


# Branch note: the branch "line 5 -> line 3" (inner `for j` loop exhausting
# without returning) is unreachable for this implementation. The inner loop
# only runs after `perm[i] < perm[i + 1]` is confirmed, and its range
# includes j = i + 1, so the swap condition is always met and the function
# returns before the inner loop can finish. No passing test can take that
# branch, so no test targets it.


def _all_non_descending_steps(n):
    """Yield (input, expected_output) pairs for all permutations of range(n)
    that are not the last (descending) permutation, using itertools as the
    reference lexicographic ordering."""
    perms = list(itertools.permutations(range(n)))
    for current, following in zip(perms, perms[1:]):
        yield list(current), list(following)


# ---------------------------------------------------------------------------
# Spec example and hand-verified cases
# ---------------------------------------------------------------------------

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
def test_all_steps_for_three_elements(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        # Only the last two elements change.
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),
        # Pivot at the very start; whole suffix is reversed.
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
        # Pivot in the middle.
        ([1, 3, 5, 4, 2], [1, 4, 2, 3, 5]),
        # Pivot at end-1 with a single larger candidate.
        ([4, 1, 2, 3], [4, 1, 3, 2]),
        # Swap candidate is the rightmost greater element, not the first.
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        # Multi-digit ints.
        ([10, 20, 30], [10, 30, 20]),
        ([10, 30, 20], [20, 10, 30]),
        # Negative integers.
        ([-3, -1, -2], [-2, -3, -1]),
        ([-2, -3, -1], [-2, -1, -3]),
        # Large magnitude values.
        ([1000, -1000, 0], [1000, 0, -1000]),
    ],
)
def test_specific_cases(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        # Pivot is the last ascent; suffix of length 2 is reversed after swap.
        ([1, 2, 5, 4, 3], [1, 3, 2, 4, 5]),
        # Pivot at index 0 with a longer descending suffix to reverse.
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        # Swap with the rightmost element greater than pivot, middle values.
        ([1, 5, 2, 4, 3], [1, 5, 3, 2, 4]),
        # Two-element suffix ascending from the pivot.
        ([5, 1, 2], [5, 2, 1]),
        # Suffix reversal must produce ascending order, not just swap.
        ([2, 6, 5, 4, 3, 1], [3, 1, 2, 4, 5, 6]),
    ],
)
def test_additional_hand_verified_cases(perm, expected):
    assert next_permutation(perm) == expected


# ---------------------------------------------------------------------------
# Exhaustive correctness against itertools reference ordering
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_matches_itertools_order_for_every_step(n):
    for current, expected in _all_non_descending_steps(n):
        assert next_permutation(current) == expected


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_chained_iteration_visits_all_permutations_in_order(n):
    perms = list(itertools.permutations(range(n)))
    current = list(perms[0])
    visited = [tuple(current)]
    for _ in range(len(perms) - 1):
        current = next_permutation(current)
        visited.append(tuple(current))
    assert visited == perms


def test_chained_iteration_for_seven_elements_reaches_last_permutation():
    n = 7
    perms = list(itertools.permutations(range(n)))
    current = list(perms[0])
    for _ in range(len(perms) - 1):
        current = next_permutation(current)
    assert current == list(perms[-1])
    assert current == list(range(n - 1, -1, -1))


@pytest.mark.parametrize("n", [3, 4, 5])
def test_result_is_strictly_greater_than_input(n):
    for current, expected in _all_non_descending_steps(n):
        result = next_permutation(current)
        assert result > current
        assert result == expected


@pytest.mark.parametrize("n", [3, 4, 5])
def test_result_is_rearrangement_of_input(n):
    for current, _ in _all_non_descending_steps(n):
        result = next_permutation(current)
        assert sorted(result) == sorted(current)
        assert len(result) == len(current)


@pytest.mark.parametrize("n", [3, 4, 5])
def test_structure_of_change_point(n):
    """The first differing index i must have a larger value in the result,
    and the suffix after i must be sorted ascending."""
    for current, _ in _all_non_descending_steps(n):
        result = next_permutation(current)
        i = next(k for k in range(len(current)) if current[k] != result[k])
        assert result[:i] == current[:i]
        assert result[i] > current[i]
        assert result[i + 1:] == sorted(result[i + 1:])


@pytest.mark.parametrize("n", [3, 4, 5])
def test_result_is_smallest_greater_permutation(n):
    """The result is the immediate successor of the input in the sorted list
    of all permutations."""
    perms = sorted(itertools.permutations(range(n)))
    index = {p: k for k, p in enumerate(perms)}
    for current, _ in _all_non_descending_steps(n):
        result = next_permutation(current)
        assert index[tuple(result)] == index[tuple(current)] + 1


def test_seeded_random_permutations_match_sorted_successor():
    """Fixed-seed random non-descending permutations of range(7) must map to
    their immediate successor in the lexicographically sorted list."""
    n = 7
    perms = sorted(itertools.permutations(range(n)))
    index = {p: k for k, p in enumerate(perms)}
    rng = random.Random(12345)
    candidates = [p for p in perms if list(p) != list(range(n - 1, -1, -1))]
    for p in rng.sample(candidates, 200):
        result = next_permutation(list(p))
        assert result == list(perms[index[p] + 1])


# ---------------------------------------------------------------------------
# Value-type and boundary behavior
# ---------------------------------------------------------------------------

def test_returns_list_type():
    result = next_permutation([1, 2, 3])
    assert isinstance(result, list)


def test_returns_new_object_not_same_reference():
    perm = [1, 2, 3]
    result = next_permutation(perm)
    assert result is not perm


def test_input_list_is_not_mutated():
    perm = [3, 2, 4, 1]
    snapshot = list(perm)
    next_permutation(perm)
    assert perm == snapshot


@pytest.mark.parametrize("perm", [[1, 2, 3], [1, 3, 2], [2, 3, 1], [1, 2, 3, 4, 5]])
def test_input_not_mutated_for_various_inputs(perm):
    snapshot = list(perm)
    next_permutation(perm)
    assert perm == snapshot


def test_repeated_calls_on_same_input_are_deterministic():
    perm = [2, 4, 3, 1]
    first = next_permutation(perm)
    second = next_permutation(perm)
    assert first == second == [3, 1, 2, 4]


def test_tuple_input_returns_list():
    result = next_permutation((1, 2, 3))
    assert result == [1, 3, 2]
    assert isinstance(result, list)


def test_large_magnitude_values_in_suffix():
    # Scanning from the right, the first ascent is at index 2 because
    # -(10**9) < 5. The swap candidate is index 3. The suffix after index 2
    # has length 1, so no reversal changes it.
    perm = [1, 10**9, -(10**9), 5]
    assert next_permutation(perm) == [1, 10**9, 5, -(10**9)]


def test_zero_and_negative_values_mixed():
    assert next_permutation([-1, 0, 1]) == [-1, 1, 0]
    assert next_permutation([0, -1, 1]) == [0, 1, -1]


def test_pivot_is_rightmost_ascent_not_leftmost():
    # Ascents exist at indices 0 and 2; the rightmost (index 2) must be used.
    assert next_permutation([1, 4, 2, 3]) == [1, 4, 3, 2]


def test_swap_uses_rightmost_greater_not_smallest_greater():
    # Pivot 1; candidates greater than 1 are 2, 3, 4 -> rightmost greater is 2.
    assert next_permutation([1, 4, 3, 2]) == [2, 1, 3, 4]


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_input", [None, 5, 3.14])
def test_non_sequence_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        next_permutation(bad_input)
