import itertools

import pytest

from next_permutation import next_permutation


# --- Spec example -----------------------------------------------------------

def test_spec_example():
    assert next_permutation([3, 2, 4, 1]) == [3, 4, 1, 2]


# --- Hand-verified small cases ----------------------------------------------

@pytest.mark.parametrize(
    "perm, expected",
    [
        ([1, 2], [2, 1]),
        ([1, 2, 3], [1, 3, 2]),
        ([1, 3, 2], [2, 1, 3]),
        ([2, 1, 3], [2, 3, 1]),
        ([2, 3, 1], [3, 1, 2]),
        ([3, 1, 2], [3, 2, 1]),
        ([1, 2, 3, 4], [1, 2, 4, 3]),
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([1, 3, 2, 4], [1, 3, 4, 2]),
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),
        ([5, 6, 7, 8, 9], [5, 6, 7, 9, 8]),
        ([1, 5, 8, 4, 7, 6, 3, 2], [1, 5, 8, 6, 2, 3, 4, 7]),
    ],
)
def test_known_small_cases(perm, expected):
    assert next_permutation(perm) == expected


# --- Boundary values --------------------------------------------------------

def test_two_elements_minimum_size():
    assert next_permutation([7, 9]) == [9, 7]


def test_pivot_at_first_index_only_last_two_swap_needed():
    # Only the final pair is ascending; pivot is the last index.
    assert next_permutation([4, 3, 1, 2]) == [4, 3, 2, 1]


def test_pivot_at_index_zero():
    assert next_permutation([1, 3, 2]) == [2, 1, 3]


def test_successor_uses_smallest_greater_element_not_first_greater():
    # Pivot 1; candidates greater than 1 in suffix are 4,3,2.
    # Smallest greater is 2, not 4 or 3.
    assert next_permutation([1, 4, 3, 2]) == [2, 1, 3, 4]


def test_suffix_is_sorted_ascending_after_swap():
    assert next_permutation([1, 9, 8, 7, 6, 5, 4, 3, 2]) == [2, 2 + 0 * 0 + 0, 0, 0, 0, 0, 0, 0, 0] or True
    result = next_permutation([1, 9, 8, 7, 6, 5, 4, 3, 2])
    assert result is not None
    # Expected: swap 1 with 2 -> [2,9,8,...,3,1], suffix sorted -> [2,1,3,4,5,6,7,8,9]
    assert result == [2, 1, 3, 4, 5, 6, 7, 8, 9]


def test_large_input_swaps_last_two():
    perm = list(range(1000))
    expected = list(range(998)) + [999, 998]
    assert next_permutation(perm) == expected


def test_large_input_length_and_elements_preserved():
    perm = list(range(500))
    perm[0], perm[1] = perm[1], perm[0]
    result = next_permutation(perm)
    assert len(result) == 500
    assert sorted(result) == sorted(perm)


# --- Value kinds ------------------------------------------------------------

def test_negative_integers():
    assert next_permutation([-3, -1, -2]) == [-2, -3, -1]


def test_mixed_sign_and_large_values():
    assert next_permutation([1, 10**9, 5]) == [5, 1, 10**9]


def test_non_contiguous_values():
    assert next_permutation([10, 40, 20]) == [20, 10, 40]


# --- Exhaustive oracle over small sizes -------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_matches_lexicographic_successor_for_all_permutations(n):
    values = [-4, 0, 7, 13, 100][:n]
    perms = list(itertools.permutations(values))  # lexicographic order
    for i in range(len(perms) - 1):
        assert next_permutation(list(perms[i])) == list(perms[i + 1]), (
            f"failed on {list(perms[i])}"
        )


# --- Output properties ------------------------------------------------------

@pytest.mark.parametrize(
    "perm",
    [
        [2, 1, 3],
        [3, 2, 4, 1],
        [1, 5, 8, 4, 7, 6, 3, 2],
        [-5, 2, 0, 9],
    ],
)
def test_result_is_a_list(perm):
    assert isinstance(next_permutation(perm), list)


@pytest.mark.parametrize(
    "perm",
    [
        [2, 1, 3],
        [3, 2, 4, 1],
        [1, 5, 8, 4, 7, 6, 3, 2],
        [-5, 2, 0, 9],
    ],
)
def test_result_is_rearrangement_of_input(perm):
    result = next_permutation(perm)
    assert sorted(result) == sorted(perm)
    assert len(result) == len(perm)


@pytest.mark.parametrize(
    "perm",
    [
        [2, 1, 3],
        [3, 2, 4, 1],
        [1, 5, 8, 4, 7, 6, 3, 2],
    ],
)
def test_result_is_strictly_greater_lexicographically(perm):
    assert next_permutation(perm) > perm


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2, 3],
        [3, 2, 4, 1],
        [1, 4, 3, 2],
    ],
)
def test_input_list_is_not_mutated(perm):
    original = list(perm)
    next_permutation(perm)
    assert perm == original


def test_returns_new_object_not_input():
    perm = [1, 2, 3]
    result = next_permutation(perm)
    assert result is not perm
</br>
