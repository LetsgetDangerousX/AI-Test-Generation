import pytest

from max_sublist_sum import max_sublist_sum


def brute_force(arr):
    return max(
        sum(arr[i:j])
        for i in range(len(arr) + 1)
        for j in range(i, len(arr) + 1)
    )


def test_docstring_example():
    assert max_sublist_sum([4, -5, 2, 1, -1, 3]) == 5


def test_empty_list():
    assert max_sublist_sum([]) == 0


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([0], 0),
        ([1], 1),
        ([7], 7),
        ([-1], 0),
        ([-100], 0),
    ],
)
def test_single_element(arr, expected):
    assert max_sublist_sum(arr) == expected


@pytest.mark.parametrize(
    "arr",
    [
        [-1, -2, -3],
        [-3, -2, -1],
        [-5, -5, -5, -5],
    ],
)
def test_all_negative_returns_zero(arr):
    assert max_sublist_sum(arr) == 0


def test_all_zeros():
    assert max_sublist_sum([0, 0, 0]) == 0


def test_all_positive_returns_total():
    assert max_sublist_sum([1, 2, 3, 4]) == 10


@pytest.mark.parametrize(
    "arr, expected",
    [
        # best sublist at the start
        ([5, 6, -20, 1, 2], 11),
        # best sublist at the end
        ([1, 2, -20, 5, 6], 11),
        # best sublist in the middle
        ([-4, 3, 8, -2], 11),
        # best sublist is the first element only
        ([10, -11, 1], 10),
        # best sublist is the last element only
        ([1, -11, 10], 10),
        # best sublist spans a negative element
        ([5, -3, 5], 7),
        # negative dip exactly cancels the prefix
        ([5, -5, 3], 5),
        # negative dip larger than the prefix resets the running sum
        ([2, -10, 3, 4], 7),
        # later segment is smaller than the earlier maximum
        ([8, -1, -20, 3], 8),
        # leading negatives
        ([-7, -8, 4, 5], 9),
        # trailing negatives
        ([4, 5, -7, -8], 9),
        # classic Kadane example
        ([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6),
        # zeros mixed in
        ([0, 3, 0, -1, 0, 4, 0], 6),
        # alternating values
        ([1, -1, 1, -1, 1], 1),
        # single positive among negatives
        ([-3, -1, 2, -4, -2], 2),
    ],
)
def test_mixed_values(arr, expected):
    assert max_sublist_sum(arr) == expected


def test_large_integers_are_exact():
    big = 10**30
    assert max_sublist_sum([big, -1, big]) == 2 * big - 1


def test_long_list():
    arr = [1, 1, -1] * 10000
    assert max_sublist_sum(arr) == 10001


def test_input_not_mutated():
    arr = [4, -5, 2, 1, -1, 3]
    max_sublist_sum(arr)
    assert arr == [4, -5, 2, 1, -1, 3]


def test_repeated_calls_are_independent():
    assert max_sublist_sum([100]) == 100
    assert max_sublist_sum([1]) == 1
    assert max_sublist_sum([]) == 0


def test_accepts_tuple():
    assert max_sublist_sum((3, -1, 4)) == 6


def test_accepts_generator():
    assert max_sublist_sum(x for x in [3, -1, 4]) == 6


@pytest.mark.parametrize(
    "arr",
    [
        [3, -2, 5, -1],
        [-2, -3, 4, -1, -2, 1, 5, -3],
        [2, -1, 2, -1, 2, -10, 4],
        [-1, 0, -2],
        [6, -7, 6, -7, 7],
    ],
)
def test_matches_brute_force(arr):
    assert max_sublist_sum(arr) == brute_force(arr)


@pytest.mark.parametrize("bad", [None, 5])
def test_non_iterable_raises_type_error(bad):
    with pytest.raises(TypeError):
        max_sublist_sum(bad)


def test_non_numeric_elements_raise_type_error():
    with pytest.raises(TypeError):
        max_sublist_sum(["a", "b"])
