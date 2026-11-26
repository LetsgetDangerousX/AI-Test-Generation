import itertools

import pytest

from next_permutation import next_permutation


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example():
    assert next_permutation([3, 2, 4, 1]) == [3, 4, 1, 2]


# ---------------------------------------------------------------------------
# Small hand-checked cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2], [2, 1]),
        ([1, 2, 3], [1, 3, 2]),
        ([1, 3, 2], [2, 1, 3]),
        ([2, 1, 3], [2, 3, 1]),
        ([2, 3, 1], [3, 1, 2]),
        ([1, 2, 3, 4], [1, 2, 4, 3]),
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([1, 3, 4, 2], [1, 4, 2, 3]),
        ([1, 5, 8, 7, 6, 4, 3, 2], [1, 6, 2, 3, 4, 5, 7, 8]),
        ([3, 1, 4, 2], [3, 2, 1, 4]),
    ],
)
def test_known_successors(perm, expected):
    assert next_permutation(perm) == expected


# ---------------------------------------------------------------------------
# Pivot and suffix boundary behavior
# ---------------------------------------------------------------------------

def test_pivot_is_rightmost_ascent_not_leftmost():
    # Ascents exist at indices 0 and 2; only the rightmost one may be used.
    assert next_permutation([1, 2, 4, 3]) == [1, 3, 2, 4]


def test_swap_uses_smallest_larger_element_from_the_right():
    # Pivot value 2; the rightmost element greater than 2 is 3, not 5.
    assert next_permutation([1, 2, 5, 3]) == [1, 3, 2, 5]


def test_last_two_elements_only_change():
    assert next_permutation([7, 8, 9, 10, 1, 2]) == [7, 8, 9, 10, 2, 1]


def test_pivot_at_front_suffix_reversed_ascending():
    assert next_permutation([0, 9, 7, 5, 3, 1]) == [1, 0, 3, 5, 7, 9]


def test_result_has_same_length_as_input():
    perm = [4, 1, 7, 2, 9, 3]
    assert len(next_permutation(perm)) == len(perm)


def test_result_is_a_list():
    assert isinstance(next_permutation([1, 2, 3]), list)


# ---------------------------------------------------------------------------
# Values: negatives, zero, large and non-contiguous ints
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm, expected",
    [
        ([-3, -2, -1], [-3, -1, -2]),
        ([-1, 0, 1], [-1, 1, 0]),
        ([0, 10, 5], [5, 0, 10]),
        ([10, 20, 30], [10, 30, 20]),
        ([1, 1000000, 999999], [999999, 1, 1000000]),
        ([-100, 50, 7, -20], [-100, 50, -20, 7]),
    ],
)
def test_values_with_signs_and_gaps(perm, expected):
    assert next_permutation(perm) == expected


# ---------------------------------------------------------------------------
# Non-mutation and fresh return value
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm",
    [[1, 2, 3], [3, 2, 4, 1], [1, 4, 3, 2], [-5, 8, 2]],
)
def test_input_is_not_mutated(perm):
    original = list(perm)
    next_permutation(perm)
    assert perm == original


def test_returns_new_object_not_input():
    perm = [1, 2, 3]
    result = next_permutation(perm)
    assert result is not perm


# ---------------------------------------------------------------------------
# Full lexicographic cycle: the sequence of successors from the sorted
# list must enumerate every permutation exactly once, in order.
# ---------------------------------------------------------------------------

def _successor_chain(start):
    chain = [list(start)]
    while True:
        nxt = next_permutation(chain[-1])
        if nxt is None:
            break
        chain.append(nxt)
    return chain


@pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
def test_full_cycle_matches_itertools_order(n):
    chain = _successor_chain(list(range(n)))
    expected = [list(p) for p in itertools.permutations(range(n))]
    assert chain == expected


@pytest.mark.parametrize(
    "values",
    [
        [-3, 0, 7, 100],
        [10, 20, 30, 40],
        [-2, -1, 5],
        [1, 2, 3, 1000],
    ],
)
def test_full_cycle_with_arbitrary_int_values(values):
    start = sorted(values)
    chain = _successor_chain(start)
    expected = [list(p) for p in itertools.permutations(start)]
    assert chain == expected


def test_successor_is_strictly_greater_each_step():
    chain = _successor_chain([0, 1, 2, 3, 4])
    for prev, nxt in zip(chain, chain[1:]):
        assert nxt > prev


def test_successor_preserves_multiset_each_step():
    chain = _successor_chain([0, 1, 2, 3, 4])
    for perm in chain:
        assert sorted(perm) == [0, 1, 2, 3, 4]


def test_cycle_length_is_factorial():
    assert len(_successor_chain(list(range(5)))) == 120


# ---------------------------------------------------------------------------
# Precondition violation: input sorted in reverse order (or too short to
# have a successor). The implementation signals this by returning None.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm",
    [
        [],
        [5],
        [2, 1],
        [3, 2, 1],
        [9, 4, 2, 1],
        [-1, -2, -3],
    ],
)
def test_reverse_sorted_input_returns_none(perm):
    assert next_permutation(perm) is None
