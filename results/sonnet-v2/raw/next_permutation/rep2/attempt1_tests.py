import itertools

import pytest

from next_permutation import next_permutation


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
        ([1, 4, 3, 2], [2, 1, 3, 4]),
        ([2, 4, 3, 1], [3, 1, 2, 4]),
        ([3, 4, 2, 1], [4, 1, 2, 3]),
        ([4, 2, 3, 1], [4, 3, 1, 2]),
        ([1, 5, 4, 3, 2], [2, 1, 3, 4, 5]),
        ([2, 1, 5, 4, 3], [2, 3, 1, 4, 5]),
        ([1, 3, 5, 4, 2], [1, 4, 2, 3, 5]),
        ([6, 2, 1, 5, 4, 3], [6, 2, 3, 1, 4, 5]),
    ],
)
def test_known_cases(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm, expected",
    [
        ([-3, -2, -1], [-3, -1, -2]),
        ([-1, -2, 0], [-1, 0, -2]),
        ([0, 5, -5], [5, -5, 0]),
        ([10, 300, 20], [20, 10, 300]),
        ([7, 100], [100, 7]),
        ([10**20, 10**21, 1], [10**21, 1, 10**20]),
    ],
)
def test_arbitrary_integer_values(perm, expected):
    assert next_permutation(perm) == expected


@pytest.mark.parametrize(
    "perm",
    [
        [1, 2],
        [3, 2, 4, 1],
        [1, 4, 3, 2],
        [1, 2, 3, 4, 5],
    ],
)
def test_input_is_not_mutated(perm):
    original = list(perm)
    result = next_permutation(perm)
    assert perm == original
    assert result is not perm


def test_returns_list():
    assert type(next_permutation([1, 2, 3])) is list


def test_tuple_input_returns_list():
    result = next_permutation((3, 2, 4, 1))
    assert type(result) is list
    assert result == [3, 4, 1, 2]


@pytest.mark.parametrize("size", [2, 3, 4, 5, 6])
def test_every_permutation_matches_lexicographic_order(size):
    ordered = [list(p) for p in itertools.permutations(range(size))]
    for current, following in zip(ordered, ordered[1:]):
        assert next_permutation(current) == following


def test_repeated_application_visits_all_permutations():
    current = [-4, 0, 3, 9]
    seen = [current]
    for _ in range(23):
        current = next_permutation(current)
        seen.append(current)
    assert seen == [list(p) for p in itertools.permutations([-4, 0, 3, 9])]


def test_long_ascending_input_swaps_last_two():
    perm = list(range(1000))
    expected = list(range(998)) + [999, 998]
    assert next_permutation(perm) == expected


def test_long_input_with_pivot_at_start():
    perm = [0] + list(range(999, 0, -1))
    expected = [1, 0] + list(range(2, 1000))
    assert next_permutation(perm) == expected


# The inputs below violate the precondition (they are sorted in reverse
# order), so no next permutation exists and the function returns None.
@pytest.mark.parametrize(
    "perm",
    [
        [],
        [1],
        [2, 1],
        [3, 2, 1],
        [10, 0, -10],
        list(range(100, 0, -1)),
    ],
)
def test_reverse_sorted_input_returns_none(perm):
    original = list(perm)
    assert next_permutation(perm) is None
    assert perm == original


# The branch from the inner loop back to the outer loop cannot be taken with
# integers: once perm[i] < perm[i + 1], the inner loop always finds a match.


@pytest.mark.parametrize("bad_input", [None, 5])
def test_input_without_length_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        next_permutation(bad_input)


@pytest.mark.parametrize("bad_input", [[1, "a"], [None, 2]])
def test_incomparable_elements_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        next_permutation(bad_input)
