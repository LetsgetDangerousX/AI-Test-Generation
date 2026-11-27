import copy

import pytest

from powerset import powerset


def expected_powerset(items):
    """Build the expected result by binary counting (first item is the top bit)."""
    n = len(items)
    return [
        [items[i] for i in range(n) if mask & (1 << (n - 1 - i))]
        for mask in range(2 ** n)
    ]


def test_empty_list():
    assert powerset([]) == [[]]


def test_single_element():
    assert powerset([1]) == [[], [1]]


def test_two_elements():
    assert powerset([1, 2]) == [[], [2], [1], [1, 2]]


def test_spec_example():
    assert powerset(["a", "b", "c"]) == [
        [],
        ["c"],
        ["b"],
        ["b", "c"],
        ["a"],
        ["a", "c"],
        ["a", "b"],
        ["a", "b", "c"],
    ]


def test_four_elements_exact_order():
    assert powerset([1, 2, 3, 4]) == [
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
    ]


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


@pytest.mark.parametrize("n", range(11))
def test_number_of_subsets(n):
    assert len(powerset(list(range(n)))) == 2 ** n


@pytest.mark.parametrize("n", range(11))
def test_exact_result_for_various_sizes(n):
    items = list(range(n))
    assert powerset(items) == expected_powerset(items)


@pytest.mark.parametrize("n", [0, 1, 5, 8])
def test_subsets_are_unique(n):
    result = powerset(list(range(n)))
    assert len({frozenset(subset) for subset in result}) == 2 ** n


@pytest.mark.parametrize("n", [0, 1, 4, 7])
def test_first_is_empty_and_last_is_full(n):
    items = list(range(n))
    result = powerset(items)
    assert result[0] == []
    assert result[-1] == items


@pytest.mark.parametrize(
    "value",
    [0, None, False, "", (), "abc"],
)
def test_single_special_element(value):
    assert powerset([value]) == [[], [value]]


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


def test_list_elements_are_not_flattened():
    assert powerset([[1, 2], []]) == [[], [[]], [[1, 2]], [[1, 2], []]]


def test_elements_are_same_objects():
    first = object()
    second = object()
    result = powerset([first, second])
    assert result[1][0] is second
    assert result[2][0] is first
    assert result[3][0] is first
    assert result[3][1] is second


@pytest.mark.parametrize("items", [[], [1], [3, 1, 2], [[1], [2]]])
def test_input_is_not_mutated(items):
    original = copy.deepcopy(items)
    powerset(items)
    assert items == original


@pytest.mark.parametrize("items", [[], [1], [1, 2, 3]])
def test_result_and_subsets_are_lists(items):
    result = powerset(items)
    assert type(result) is list
    assert all(type(subset) is list for subset in result)


def test_subsets_are_distinct_objects():
    result = powerset([1, 2, 3])
    assert len({id(subset) for subset in result}) == len(result)


def test_full_subset_is_not_the_input_object():
    items = [1, 2, 3]
    result = powerset(items)
    assert result[-1] is not items


def test_mutating_result_does_not_affect_later_calls():
    first_result = powerset([])
    first_result[0].append("changed")
    first_result.append(["extra"])
    assert powerset([]) == [[]]


def test_repeated_calls_give_same_result():
    items = [1, 2]
    assert powerset(items) == powerset(items)
    assert powerset(items) == [[], [2], [1], [1, 2]]


@pytest.mark.parametrize("bad_input", [5, 1.5, True])
def test_non_iterable_truthy_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        powerset(bad_input)
