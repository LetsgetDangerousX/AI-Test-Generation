```python
import itertools

import pytest

from next_permutation import next_permutation


# Hand-computed cases: (input, expected next permutation)
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([3, 2, 4, 1], [3, 4, 1, 2]),          # spec example
        ([1, 2], [2, 1]),                      # smallest possible length
        ([1, 2, 3], [1, 3, 2]),
        ([1, 3, 2], [2, 1, 3]),
        ([2, 1, 3], [2, 3, 1]),
        ([2, 3, 1], [3, 1, 2]),
        ([3, 1, 2], [3, 2, 1]),                # penultimate -> last permutation
        ([1, 2, 3, 4], [1, 2, 4, 3]),          # swap only at the tail
        ([1, 2, 4, 3], [1, 3, 2, 4]),          # suffix reversal needed
        ([1, 2, 3, 5, 4], [1, 2, 4, 3, 5]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),    # first permutation of length 5
        ([1, 4, 3, 2], [2, 1, 3, 4]),          # pivot at index 0
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),    # pivot at index 0, long suffix
        ([1, 5], [5, 1]),
    ],
)
def test_known_next_permutation(perm, expected):
    assert next_permutation(perm) == expected


# Pivot is the second-to-last element: the outer loop stops at i = n-2 on
# the first iteration, and the suffix is exactly one element.
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2, 3], [1, 3, 2]),
        ([5, 1, 2, 3, 4], [5, 1, 2, 4, 3]),
        ([7, 8, 9, 6], [7, 8, 9, 6][:0] + [7, 8, 6, 9]),
    ],
)
def test_pivot_at_second_to_last_position(perm, expected):
    assert next_permutation(perm) == expected


# Pivot is found several positions left of the end, so the outer loop
# must skip over a descending tail before finding it.
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2, 6, 5, 4, 3], [1, 3, 2, 4, 5, 6]),
        ([2, 5, 4, 3, 1], [3, 1, 2, 4, 5]),
        ([1, 4, 3, 2, 1 + 10], [1, 4, 3, 10, 2][:0] + [2, 1, 3, 4, 10]),
    ],
)
def test_pivot_found_after_skipping_descending_tail(perm, expected):
    assert next_permutation(perm) == expected


# The rightmost element greater than the pivot is the one swapped in;
# elements further left that are also greater must not be chosen.
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 3, 5, 4, 2], [1, 4, 2, 3, 5]),
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        ([1, 6, 5, 4, 3, 2], [2, 1, 3, 4, 5, 6]),
    ],
)
def test_swaps_with_rightmost_larger_element(perm, expected):
    assert next_permutation(perm) == expected


# Inputs that are not in reverse order and have no descending-suffix
# shortcut: every index of the outer loop is visited before a pivot is found.
def test_pivot_is_first_ascending_pair_from_right():
    assert next_permutation([1, 9, 8, 7, 2, 3]) == [1, 9, 8, 7, 3, 2]


def test_non_consecutive_ints():
    assert next_permutation([10, 200, 3]) == [200, 3, 10]


def test_negative_ints():
    assert next_permutation([-3, -1, -2]) == [-2, -3, -1]


def test_mixed_sign_ints():
    assert next_permutation([-1, 0, 1]) == [-1, 1, 0]


def test_large_magnitude_ints():
    assert next_permutation([1, 10**9, 10**6]) == [10**6, 1, 10**9]


def test_non_int_comparable_values_work():
    assert next_permutation(["a", "b", "c"]) == ["a", "c", "b"]


# Precondition excludes reverse-sorted input, but the function's behavior
# for it is still observable: no successor exists, so it returns None.
@pytest.mark.parametrize(
    "perm",
    [
        [2, 1],
        [3, 2, 1],
        [5, 4, 3, 2, 1],
        [10, 3, 2, 1],
    ],
)
def test_reverse_sorted_input_has_no_successor_and_returns_none(perm):
    assert next_permutation(perm) is None


# Degenerate lengths: no pair of adjacent elements exists, so the outer
# loop never runs and the function returns None.
@pytest.mark.parametrize("perm", [[], [1], [42]])
def test_length_zero_or_one_returns_none(perm):
    assert next_permutation(perm) is None


def test_returns_list_for_list_input():
    result = next_permutation([1, 3, 2])
    assert isinstance(result, list)


def test_result_is_a_new_object():
    data = [1, 3, 2]
    result = next_permutation(data)
    assert result is not data


def test_input_is_not_mutated():
    data = [3, 2, 4, 1]
    snapshot = list(data)
    next_permutation(data)
    assert data == snapshot


@pytest.mark.parametrize(
    "data",
    [[1, 2, 3], [1, 3, 2], [2, 4, 1, 3], [1, 5, 4, 3, 2]],
)
def test_input_not_mutated_for_various_inputs(data):
    snapshot = list(data)
    next_permutation(data)
    assert data == snapshot


def test_result_has_same_length_and_elements():
    data = [4, 1, 3, 2, 5]
    result = next_permutation(data)
    assert len(result) == len(data)
    assert sorted(result) == sorted(data)


def test_result_is_strictly_greater_than_input():
    data = [2, 4, 1, 3]
    assert next_permutation(data) > data


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_chain_visits_all_permutations_in_lexicographic_order(n):
    values = list(range(n))
    expected = [list(p) for p in itertools.permutations(values)]
    last = sorted(values, reverse=True)

    current = list(values)
    visited = [list(current)]
    while current != last:
        current = next_permutation(current)
        visited.append(current)

    assert visited == expected


@pytest.mark.parametrize(
    "perm",
    [
        [1, 3, 2],
        [2, 1, 3],
        [2, 4, 1, 3],
        [3, 1, 4, 2],
        [4, 2, 3, 1, 0],
    ],
)
def test_result_is_smallest_permutation_greater_than_input(perm):
    candidates = [
        list(p)
        for p in itertools.permutations(sorted(perm))
        if list(p) > perm
    ]
    assert next_permutation(perm) == min(candidates)


@pytest.mark.parametrize("perm", [[1, 2, 3], [2, 1, 3], [3, 1, 2, 4]])
def test_applying_twice_matches_two_steps_of_brute_force(perm):
    once = next_permutation(perm)
    twice = next_permutation(once)

    candidates = [
        list(p)
        for p in itertools.permutations(sorted(perm))
        if list(p) > once
    ]
    assert twice == min(candidates)


# Brute-force cross-check over every permutation of length 4 that has a
# successor: the result must match the reference implementation exactly.
def test_every_length_four_permutation_matches_reference():
    base = [0, 1, 2, 3]
    for p in itertools.permutations(base):
        perm = list(p)
        if perm == sorted(base, reverse=True):
            continue
        greater = [list(q) for q in itertools.permutations(base) if list(q) > perm]
        assert next_permutation(perm) == min(greater)


# NOTE: The inner loop in the implementation (line 5) always returns on or
# before j == i + 1, because the outer check guarantees perm[i] < perm[i+1].
# Therefore the branch "line 5 -> line 3" (inner loop exhausting without a
# match) cannot be reached by any valid integer input, and no test can force
# it without changing the implementation or violating the outer check.
</answer>
