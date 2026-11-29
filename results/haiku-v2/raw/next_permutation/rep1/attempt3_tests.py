import itertools

import pytest

from next_permutation import next_permutation


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_reverse_sorted(seq):
    return all(seq[k] > seq[k + 1] for k in range(len(seq) - 1))


def _walk_from(start):
    """Repeatedly apply next_permutation from `start` until it yields None.

    A hard iteration bound prevents a faulty implementation that never
    terminates from hanging the test run.
    """
    n = len(start)
    bound = 1
    for k in range(2, n + 1):
        bound *= k
    bound += 5

    sequence = [list(start)]
    current = list(start)
    for _ in range(bound):
        nxt = next_permutation(current)
        if nxt is None:
            return sequence
        sequence.append(nxt)
        current = nxt
    raise AssertionError("next_permutation did not terminate in expected steps")


def _reference_next(perm):
    """Independent reference implementation used for cross-checking.

    Returns None when perm is in reverse-sorted order (no successor).
    """
    perm = list(perm)
    n = len(perm)
    pivot = None
    for i in range(n - 2, -1, -1):
        if perm[i] < perm[i + 1]:
            pivot = i
            break
    if pivot is None:
        return None
    successor = min(
        (k for k in range(pivot + 1, n) if perm[k] > perm[pivot]),
        key=lambda k: perm[k],
    )
    perm[pivot], perm[successor] = perm[successor], perm[pivot]
    perm[pivot + 1:] = sorted(perm[pivot + 1:])
    return perm


def _scripted_type(answers):
    """Return a wrapper class whose __lt__ returns the scripted answers in order.

    Used only to drive the otherwise-unreachable fall-through path where the
    inner search loop exhausts without finding a successor. With a consistent
    total order that path cannot occur, because j == i + 1 always satisfies
    perm[i] < perm[j] once line 4 has passed. A scripted comparator is the
    only way to make the second comparison disagree with the first.
    """
    answer_iter = iter(answers)

    class Scripted:
        def __init__(self, v):
            self.v = v

        def __lt__(self, other):
            return next(answer_iter)

    return Scripted


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

def test_spec_example():
    assert next_permutation([3, 2, 4, 1]) == [3, 4, 1, 2]


# ---------------------------------------------------------------------------
# Normal and edge cases with exact expected values
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm, expected",
    [
        # Length 2 boundary
        ([1, 2], [2, 1]),
        # Length 3, every non-final step
        ([1, 2, 3], [1, 3, 2]),
        ([1, 3, 2], [2, 1, 3]),
        ([2, 1, 3], [2, 3, 1]),
        ([2, 3, 1], [3, 1, 2]),
        ([3, 1, 2], [3, 2, 1]),
        # Length 4
        ([1, 2, 3, 4], [1, 2, 4, 3]),
        ([1, 2, 4, 3], [1, 3, 2, 4]),
        ([1, 3, 2, 4], [1, 3, 4, 2]),
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        ([3, 2, 4, 1], [3, 4, 1, 2]),
        # Length 5
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),
        ([1, 3, 2, 5, 4], [1, 3, 4, 2, 5]),
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
        # Only the last element of the array needs to change
        ([4, 1, 2, 3, 9], [4, 1, 2, 9, 3]),
        # Pivot is the very first element
        ([0, 9, 8, 7], [7, 0, 8, 9]),
        # Pivot is the last element that can rise (suffix is fully descending)
        ([2, 5, 4, 3, 1], [3, 1, 2, 4, 5]),
    ],
    ids=lambda v: str(v),
)
def test_known_next_permutations(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        # Negative integers
        ([-3, -1, -2], [-2, -3, -1]),
        ([-1, 0, 1], [-1, 1, 0]),
        # Non-contiguous, large magnitude values
        ([10, 20, 30], [10, 30, 20]),
        ([100, 300, 200], [200, 100, 300]),
        ([1000000, 2000000], [2000000, 1000000]),
        # Pivot -5 at index 1 swaps with 5; one-element suffix stays as-is.
        ([0, -5, 5], [0, 5, -5]),
        ([-5, 0, 5], [-5, 5, 0]),
        # Pivot 0 at index 0 swaps with 5 (index 1); suffix [0, -5] sorts to [-5, 0].
        ([0, 5, -5], [5, -5, 0]),
    ],
    ids=lambda v: str(v),
)
def test_non_contiguous_and_negative_values(perm, expected):
    assert next_permutation(perm) == expected


# ---------------------------------------------------------------------------
# Pivot and swap selection: the suffix element chosen must be the rightmost
# element strictly greater than the pivot, and the suffix must be sorted
# ascending afterward.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm, expected",
    [
        # Rightmost element greater than pivot 1 is 2 (index 2), not 3 (index 1)
        ([1, 3, 2], [2, 1, 3]),
        # Rightmost greater than pivot 2 is 3 at index 3
        ([2, 1, 4, 3], [2, 3, 1, 4]),
        # Pivot 2 at index 2 swaps with 3 at index 3; suffix is length 1.
        ([1, 4, 2, 3], [1, 4, 3, 2]),
        # Pivot 2 at index 2 swaps with 3 at index 4; suffix [4, 2] sorts to [2, 4].
        ([1, 5, 2, 4, 3], [1, 5, 3, 2, 4]),
        # Pivot at the start with several suffix elements above it
        ([1, 9, 7, 5, 3], [3, 1, 5, 7, 9]),
        # Pivot 0 at index 0. Candidates above 0 are 4, 2, 1 at indices 1-3.
        # The rightmost candidate is 1 at index 3, so it is swapped in.
        # The suffix [4, 2, 0] then sorts ascending to [0, 2, 4].
        ([0, 4, 2, 1], [1, 0, 2, 4]),
    ],
    ids=lambda v: str(v),
)
def test_pivot_and_swap_selection(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 4, 2, 3],
        [0, 9, 8, 7, 1],
        [-2, 5, -7, 3],
    ],
)
def test_matches_reference_implementation(perm):
    assert next_permutation(perm) == _reference_next(perm)


# ---------------------------------------------------------------------------
# Inner search loop exhausting without a match (line 5 -> line 3).
# Driven by a scripted comparator so that the second comparison on line 6
# disagrees with the first comparison on line 4.
# ---------------------------------------------------------------------------

def test_inner_loop_fallthrough_returns_none_when_no_other_pivot():
    # Line 4 at i=0 is True; line 6 at j=1 is False, so the inner loop exits.
    # The outer loop has no more indices, so the function returns None.
    Scripted = _scripted_type([True, False])
    perm = [Scripted(1), Scripted(2)]
    assert next_permutation(perm) is None


def test_inner_loop_fallthrough_then_outer_loop_finds_later_pivot():
    # i=1: line 4 True, line 6 (j=2) False -> inner loop falls through.
    # i=0: line 4 True, line 6 (j=2) True -> swap 1 and 3, then reverse suffix.
    # [1, 2, 3] -> swap -> [3, 2, 1] -> reverse suffix -> [3, 1, 2].
    Scripted = _scripted_type([True, False, True, True])
    perm = [Scripted(1), Scripted(2), Scripted(3)]
    result = next_permutation(perm)
    assert [x.v for x in result] == [3, 1, 2]


def test_repeated_inner_fallthroughs_across_all_pivots_return_none():
    # i=1: line 4 True, j=2 False (fall through).
    # i=0: line 4 True, j=2 False, j=1 False (fall through).
    # Outer loop exhausted, so the function returns None.
    Scripted = _scripted_type([True, False, True, False, False])
    perm = [Scripted(1), Scripted(2), Scripted(3)]
    assert next_permutation(perm) is None


# ---------------------------------------------------------------------------
# Input handling
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 2, 3, 4, 5],
        [-3, -1, -2],
    ],
)
def test_does_not_mutate_input(perm):
    original = list(perm)
    next_permutation(perm)
    assert perm == original


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 2, 3, 4, 5, 6],
        [10, 20, 30, 40],
        [-3, -1, -2],
    ],
)
def test_result_is_permutation_of_input(perm):
    result = next_permutation(perm)
    assert sorted(result) == sorted(perm)


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 2, 3, 4, 5],
    ],
)
def test_result_length_is_preserved(perm):
    assert len(next_permutation(perm)) == len(perm)


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 2, 3, 4, 5],
        [-3, -1, -2],
    ],
)
def test_result_is_strictly_greater_lexicographically(perm):
    assert next_permutation(perm) > perm


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 2, 3, 4, 5],
    ],
)
def test_result_is_a_new_list_object(perm):
    result = next_permutation(perm)
    assert result is not perm
    assert isinstance(result, list)


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        next_permutation(None)


def test_tuple_input_is_not_list_so_result_is_not_tuple_equal():
    # The function copies via list(), so a tuple input yields a list result.
    result = next_permutation((1, 2, 3))
    assert result == [1, 3, 2]
    assert isinstance(result, list)


# ---------------------------------------------------------------------------
# Full-sequence checks: walking from the smallest permutation must enumerate
# every permutation exactly once, in lexicographic order.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_walk_from_sorted_matches_itertools_permutations(n):
    values = [10 * (k + 1) for k in range(n)]
    expected = [list(p) for p in itertools.permutations(values)]
    assert _walk_from(values) == expected


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_walk_produces_factorial_count_of_distinct_permutations(n):
    values = list(range(n))
    sequence = _walk_from(values)
    factorial = 1
    for k in range(2, n + 1):
        factorial *= k
    assert len(sequence) == factorial
    assert len({tuple(p) for p in sequence}) == factorial


@pytest.mark.parametrize("n", [3, 4, 5])
def test_each_step_strictly_increases_and_ends_descending(n):
    values = list(range(1, n + 1))
    sequence = _walk_from(values)
    for before, after in zip(sequence, sequence[1:]):
        assert after > before
    assert sequence[-1] == sorted(values, reverse=True)


def test_no_permutation_is_skipped_for_n3():
    sequence = _walk_from([1, 2, 3])
    assert sequence == [
        [1, 2, 3],
        [1, 3, 2],
        [2, 1, 3],
        [2, 3, 1],
        [3, 1, 2],
        [3, 2, 1],
    ]


def test_walk_from_arbitrary_middle_start_is_consistent():
    # Starting partway through the sequence should still yield the exact tail.
    start = [2, 3, 1]
    sequence = _walk_from(start)
    assert sequence == [
        [2, 3, 1],
        [3, 1, 2],
        [3, 2, 1],
    ]


def test_walk_from_n4_agrees_with_reference_at_every_step():
    values = [1, 2, 3, 4]
    current = list(values)
    for _ in range(23):
        expected = _reference_next(current)
        actual = next_permutation(current)
        assert actual == expected
        current = actual
    assert current == [4, 3, 2, 1]


# ---------------------------------------------------------------------------
# Reverse-sorted (no successor) inputs, including vacuous cases.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perm",
    [
        [3, 2, 1],
        [4, 3, 2, 1],
        [9, 5, 0, -4],
        [2, 1],
        [],
        [7],
    ],
)
def test_reverse_sorted_input_has_no_successor(perm):
    assert _is_reverse_sorted(perm) or len(perm) < 2
    assert next_permutation(perm) is None
