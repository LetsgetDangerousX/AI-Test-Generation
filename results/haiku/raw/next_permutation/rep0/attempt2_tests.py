import itertools
import random

import pytest

from next_permutation import next_permutation


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _successor_chain(start):
    chain = [list(start)]
    while True:
        nxt = next_permutation(chain[-1])
        if nxt is None:
            break
        chain.append(nxt)
    return chain


def _reference_next(perm):
    """Brute-force reference: the next permutation in sorted lexicographic order,
    or None if perm is the last one (reverse-sorted)."""
    ordered = sorted(perm)
    all_perms = [list(p) for p in itertools.permutations(ordered)]
    idx = all_perms.index(list(perm))
    if idx == len(all_perms) - 1:
        return None
    return all_perms[idx + 1]


class _ScriptedLT:
    """Element whose '<' comparison answers come from a shared script.

    Used only to drive the inner-search fall-through path, which cannot be
    reached with a consistent total order on unique ints. The first '<'
    evaluation in the whole list returns True (ascent found); every later
    evaluation returns False (no larger element to the right).
    """

    def __init__(self, value, state):
        self.value = value
        self.state = state

    def __lt__(self, other):
        self.state["calls"] += 1
        return self.state["calls"] == 1

    def __repr__(self):
        return f"_ScriptedLT({self.value})"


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


def test_pivot_at_index_zero_with_only_one_candidate():
    assert next_permutation([2, 3, 1]) == [3, 1, 2]


def test_suffix_after_pivot_is_sorted_ascending_not_left_unsorted():
    # Rightmost ascent is at index 3 (2 < 4). Its suffix is [2]; swapping
    # 2 and 4 gives [1, 5, 3, 4, 2]. The suffix after the pivot is a single
    # element, so the result is determined by the swap alone.
    assert next_permutation([1, 5, 3, 2, 4]) == [1, 5, 3, 4, 2]


def test_suffix_is_reversed_to_ascending_after_swap():
    # Pivot 1 at index 0; rightmost larger element is 4 (index 4).
    # Swap -> [4, 5, 3, 2, 1]; suffix [5, 3, 2, 1] reversed -> [1, 2, 3, 5].
    assert next_permutation([1, 5, 3, 2, 4]) != [4, 5, 3, 2, 1]
    assert next_permutation([1, 3, 5, 4, 2]) == [1, 4, 2, 3, 5]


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
        # Pivot -100 (index 0); rightmost larger element is -20 (index 3).
        # Swap -> [-20, 50, 7, -100]; reverse suffix -> [-20, -100, 7, 50].
        ([-100, 50, 7, -20], [-20, -100, 7, 50]),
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
# Randomized cross-check against a brute-force reference (fixed seed).
# ---------------------------------------------------------------------------

def _seeded_samples(count, size, seed):
    rng = random.Random(seed)
    pool = [-50, -7, -1, 0, 2, 3, 9, 14, 100, 511]
    samples = []
    while len(samples) < count:
        perm = rng.sample(pool, size)
        if perm == sorted(perm, reverse=True):
            continue  # precondition: not reverse-sorted
        samples.append(perm)
    return samples


@pytest.mark.parametrize("size", [3, 4, 5, 6])
def test_random_inputs_match_reference(size):
    for perm in _seeded_samples(count=25, size=size, seed=20240601 + size):
        assert next_permutation(perm) == _reference_next(perm), perm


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


@pytest.mark.parametrize("perm", [[9, 4, 2, 1], [5, 4, 3, 2, 1], [0, -1, -2, -3, -4, -5]])
def test_last_permutation_in_cycle_returns_none(perm):
    assert next_permutation(perm) is None


# ---------------------------------------------------------------------------
# Inner-loop fall-through branch (line 5 -> line 3).
# With a consistent order on unique ints this is unreachable, because the
# ascent at i guarantees j = i + 1 matches. To exercise it, use elements
# whose '<' answers are scripted: the ascent check succeeds once, and the
# search for a larger element to the right then finds nothing. The loop
# must exhaust and the function must return None rather than crash.
# ---------------------------------------------------------------------------

def test_inner_search_exhaustion_falls_through_to_none():
    state = {"calls": 0}
    perm = [_ScriptedLT(1, state), _ScriptedLT(2, state)]
    assert next_permutation(perm) is None


def test_inner_search_exhaustion_with_longer_list_falls_through_to_none():
    state = {"calls": 0}
    perm = [_ScriptedLT(v, state) for v in (1, 2, 3)]
    # The first comparison (outer ascent check at i = 1) returns True,
    # so the inner search runs over j = 2 and then finishes with no match
    # on every remaining comparison. The outer loop then continues and
    # must also fall through without returning a value.
    result = next_permutation(perm)
    assert result is None
