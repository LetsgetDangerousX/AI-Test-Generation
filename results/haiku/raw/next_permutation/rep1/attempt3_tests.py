import itertools

import pytest

from next_permutation import next_permutation


def _successor_table(values):
    ordered = [list(p) for p in itertools.permutations(sorted(values))]
    return {tuple(ordered[k]): ordered[k + 1] for k in range(len(ordered) - 1)}, tuple(ordered[-1])


# Hand-computed successors covering small and mid-size inputs.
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
        ([1, 2, 4, 3], [1, 3, 2, 4]),
        ([1, 2, 3, 5, 4], [1, 2, 4, 3, 5]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
        ([1, 5], [5, 1]),
        ([2, 4, 1, 3], [2, 4, 3, 1]),
    ],
)
def test_known_successor(perm, expected):
    assert next_permutation(perm) == expected


# Pivot is the second-to-last element: the suffix has exactly one element.
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2, 3], [1, 3, 2]),
        ([5, 1, 2, 3, 4], [5, 1, 2, 4, 3]),
        ([7, 8, 9, 6], [7, 9, 6, 8]),
    ],
)
def test_pivot_at_second_to_last_position(perm, expected):
    assert next_permutation(perm) == expected


# Pivot lies several positions left of the end, past a descending tail.
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2, 6, 5, 4, 3], [1, 3, 2, 4, 5, 6]),
        ([2, 5, 4, 3, 1], [3, 1, 2, 4, 5]),
        ([1, 9, 8, 7, 2, 3], [1, 9, 8, 7, 3, 2]),
    ],
)
def test_pivot_found_after_skipping_descending_tail(perm, expected):
    assert next_permutation(perm) == expected


# The rightmost element greater than the pivot is swapped in.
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


# The suffix after the pivot must be reversed (ascending), not left as is.
@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2, 3, 4], [1, 2, 4, 3]),
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
    ],
)
def test_suffix_is_reversed_to_ascending(perm, expected):
    result = next_permutation(perm)
    assert result == expected
    suffix_start = next(i for i in range(len(perm)) if perm[i] != expected[i])
    assert result[suffix_start + 1:] == sorted(result[suffix_start + 1:])


# Non-trivial value sets: negatives, mixed signs, non-consecutive, large magnitudes.
def test_non_consecutive_ints():
    assert next_permutation([10, 200, 3]) == [200, 3, 10]


def test_negative_ints():
    assert next_permutation([-3, -1, -2]) == [-2, -3, -1]


def test_mixed_sign_ints():
    assert next_permutation([-1, 0, 1]) == [-1, 1, 0]


def test_negative_two_element_non_reverse():
    assert next_permutation([-2, -1]) == [-1, -2]


def test_large_magnitude_ints():
    assert next_permutation([1, 10**9, 10**6]) == [10**6, 1, 10**9]


def test_string_values_work():
    assert next_permutation(["a", "b", "c"]) == ["a", "c", "b"]


# Reverse-sorted input has no successor; the function falls through and returns None.
@pytest.mark.parametrize(
    "perm",
    [
        [2, 1],
        [3, 2, 1],
        [5, 4, 3, 2, 1],
        [10, 3, 2, 1],
        [-1, -2, -3],
    ],
)
def test_reverse_sorted_input_returns_none(perm):
    assert next_permutation(perm) is None


# No adjacent ascending pair exists for lengths 0 and 1.
@pytest.mark.parametrize("perm", [[], [1], [42], [-5]])
def test_length_zero_or_one_returns_none(perm):
    assert next_permutation(perm) is None


def test_returns_list_for_list_input():
    assert isinstance(next_permutation([1, 3, 2]), list)


def test_result_is_a_new_object():
    data = [1, 3, 2]
    result = next_permutation(data)
    assert result is not data


@pytest.mark.parametrize(
    "data",
    [[3, 2, 4, 1], [1, 2, 3], [1, 3, 2], [2, 4, 1, 3], [1, 5, 4, 3, 2]],
)
def test_input_is_not_mutated(data):
    snapshot = list(data)
    next_permutation(data)
    assert data == snapshot


def test_result_preserves_multiset_of_elements():
    data = [4, 1, 3, 2, 5]
    result = next_permutation(data)
    assert len(result) == len(data)
    assert sorted(result) == sorted(data)


def test_result_is_strictly_greater_than_input():
    data = [2, 4, 1, 3]
    assert next_permutation(data) > data


# Repeatedly applying the function from the identity must visit every
# permutation exactly once, in lexicographic order.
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


# Brute-force reference: the successor table built from sorted permutations
# must match the function for every non-terminal permutation.
@pytest.mark.parametrize(
    "values",
    [
        [0, 1, 2],
        [0, 1, 2, 3],
        [-7, 3, 11, 50],
        [1, 2, 3, 4, 5],
    ],
)
def test_matches_reference_successor_for_every_permutation(values):
    table, last = _successor_table(values)
    for key, successor in table.items():
        assert next_permutation(list(key)) == successor
    assert next_permutation(list(last)) is None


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
def test_applying_twice_matches_brute_force_two_steps(perm):
    once = next_permutation(perm)
    twice = next_permutation(once)

    candidates = [
        list(p)
        for p in itertools.permutations(sorted(perm))
        if list(p) > once
    ]
    assert twice == min(candidates)


# The inner search loop can only exhaust without finding a larger element if
# the comparison is inconsistent between calls. This comparator reports "less
# than" exactly once (the first call, made by the ascending-pair check) and
# False afterwards, so the inner loop runs to completion without a match and
# the outer loop continues leftward.
class _OneShotLess:
    def __init__(self, value, state):
        self.value = value
        self.state = state

    def __lt__(self, other):
        self.state["calls"] += 1
        return self.state["calls"] == 1 and self.value < other.value


@pytest.mark.parametrize("length", [3, 4, 5])
def test_inner_search_exhausts_without_match_returns_none(length):
    state = {"calls": 0}
    perm = [_OneShotLess(v, state) for v in range(length)]
    assert next_permutation(perm) is None
    assert [p.value for p in perm] == list(range(length))


def test_inner_search_exhaustion_does_not_mutate_input():
    state = {"calls": 0}
    perm = [_OneShotLess(v, state) for v in (1, 2, 3, 4)]
    before = [p.value for p in perm]
    next_permutation(perm)
    assert [p.value for p in perm] == before
