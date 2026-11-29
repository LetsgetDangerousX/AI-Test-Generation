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
        ([1, 4, 3, 2], [2, 1, 3, 4]),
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
        # Mixed signs and zero
        ([0, -5, 5], [5, -5, 0]),
    ],
    ids=lambda v: str(v),
)
def test_non_contiguous_and_negative_values(perm, expected):
    assert next_permutation(perm) == expected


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


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        next_permutation(None)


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
