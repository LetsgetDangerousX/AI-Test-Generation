import pytest

from powerset import powerset


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], [[]]),
        (["a"], [[], ["a"]]),
        (["a", "b"], [[], ["b"], ["a"], ["a", "b"]]),
        (
            ["a", "b", "c"],
            [
                [],
                ["c"],
                ["b"],
                ["b", "c"],
                ["a"],
                ["a", "c"],
                ["a", "b"],
                ["a", "b", "c"],
            ],
        ),
        (
            [1, 2, 3, 4],
            [
                [],
                [4],
                [3],
                [3, 4],
                [2],
                [2, 4],
                [2, 3],
                [2, 3, 4],
                [1],
                [1, 4],
                [1, 3],
                [1, 3, 4],
                [1, 2],
                [1, 2, 4],
                [1, 2, 3],
                [1, 2, 3, 4],
            ],
        ),
    ],
)
def test_exact_output_and_order(arr, expected):
    assert powerset(arr) == expected


def test_unsorted_input_keeps_input_order():
    assert powerset([3, 1, 2]) == [
        [],
        [2],
        [1],
        [1, 2],
        [3],
        [3, 2],
        [3, 1],
        [3, 1, 2],
    ]


@pytest.mark.parametrize("element", [0, None, False, "", (), []])
def test_single_falsy_element_is_kept(element):
    assert powerset([element]) == [[], [element]]


def test_multiple_falsy_elements():
    assert powerset([0, None, ""]) == [
        [],
        [""],
        [None],
        [None, ""],
        [0],
        [0, ""],
        [0, None],
        [0, None, ""],
    ]


def test_unhashable_elements():
    assert powerset([[1], {"a": 2}]) == [
        [],
        [{"a": 2}],
        [[1]],
        [[1], {"a": 2}],
    ]


def test_nested_list_is_not_flattened():
    assert powerset([[1, 2]]) == [[], [[1, 2]]]


def test_elements_are_not_copied():
    item = [1]
    result = powerset([item])
    assert result[1][0] is item


@pytest.mark.parametrize("size", [0, 1, 2, 5, 10])
def test_number_of_subsets(size):
    assert len(powerset(list(range(size)))) == 2 ** size


@pytest.mark.parametrize("size", [1, 5, 10])
def test_subsets_are_unique(size):
    result = powerset(list(range(size)))
    assert len({tuple(subset) for subset in result}) == 2 ** size


def test_order_matches_binary_counting_for_larger_input():
    size = 8
    arr = list(range(size))
    expected = [
        [arr[i] for i in range(size) if mask & (1 << (size - 1 - i))]
        for mask in range(2 ** size)
    ]
    assert powerset(arr) == expected


def test_first_is_empty_and_last_is_full_set():
    arr = [5, 6, 7, 8, 9]
    result = powerset(arr)
    assert result[0] == []
    assert result[-1] == [5, 6, 7, 8, 9]


@pytest.mark.parametrize("arr", [[], [1], [1, 2, 3]])
def test_returns_list_of_lists(arr):
    result = powerset(arr)
    assert type(result) is list
    assert all(type(subset) is list for subset in result)


def test_input_is_not_mutated():
    arr = [1, 2, 3]
    powerset(arr)
    assert arr == [1, 2, 3]


def test_full_subset_is_not_the_input_object():
    arr = [1, 2, 3]
    result = powerset(arr)
    assert all(subset is not arr for subset in result)


def test_subsets_are_distinct_objects():
    result = powerset([1, 2, 3])
    assert len({id(subset) for subset in result}) == 8


def test_mutating_one_subset_does_not_affect_others():
    result = powerset([1, 2])
    result[0].append(99)
    assert result == [[99], [2], [1], [1, 2]]


def test_mutating_result_does_not_affect_later_calls():
    first = powerset([])
    first[0].append(99)
    first.append([100])
    assert powerset([]) == [[]]


def test_repeated_calls_give_same_result():
    arr = ["x", "y"]
    expected = [[], ["y"], ["x"], ["x", "y"]]
    assert powerset(arr) == expected
    assert powerset(arr) == expected


@pytest.mark.parametrize("bad_input", [5, 1.5, True])
def test_truthy_non_iterable_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        powerset(bad_input)
