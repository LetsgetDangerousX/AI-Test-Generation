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
        ([1, 2, 3, 4, 5], [1, 2, 3, 5, 4]),   # first permutation of length 5
        ([1, 4, 3, 2], [2, 1, 3, 4]),          # pivot at index 0
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),    # pivot at index 0, long suffix
        ([1, 5], [5, 1]),
    ],
)
def test_known_next_permutation(perm, expected):
    assert next_permutation(perm) == expected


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
