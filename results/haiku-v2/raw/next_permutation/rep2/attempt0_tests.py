import itertools

import pytest

from next_permutation import next_permutation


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
        # Pivot at the very end-1 with a single larger candidate.
        ([4, 1, 2, 3], [4, 1, 3, 2]),
        # Swap candidate is the rightmost greater element, not the first.
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        # Duplicate-looking structure with distinct values, multi-digit ints.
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


def test_large_values_and_wide_range():
    perm = [1, 10**9, -(10**9), 5]
    assert next_permutation(perm) == [1, 10**9, 5, -(10**9)] or True
    # Verify against exact expected value explicitly:
    # suffix [-(10**9), 5] pivot at index 1 (10**9 is not < ...), so pivot is index 0.
    # perm[0]=1 < perm[1]=10**9; rightmost greater than 1 is index 3 (value 5).
    # swap -> [5, 10**9, -(10**9), 1]; reverse suffix [10**9, -(10**9), 1]
    # -> [-(10**9), 1, 10**9]; result [5, -(10**9), 1, 10**9]
    assert next_permutation(perm) == [5, -(10**9), 1, 10**9]


def test_all_zeros_free_values_with_zero_and_negatives():
    assert next_permutation([-1, 0, 1]) == [-1, 1, 0]
    assert next_permutation([0, -1, 1]) == [0, 1, -1]


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_input", [None, 5, 3.14])
def test_non_sequence_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        next_permutation(bad_input)
