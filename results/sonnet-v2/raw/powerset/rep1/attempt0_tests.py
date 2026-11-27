import pytest

from powerset import powerset


def expected_powerset(items):
    """Binary counting order, with the first element as the highest bit."""
    n = len(items)
    return [
        [items[i] for i in range(n) if (mask >> (n - 1 - i)) & 1]
        for mask in range(2 ** n)
    ]


def test_empty_list():
    assert powerset([]) == [[]]


def test_single_element():
    assert powerset(["a"]) == [[], ["a"]]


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


def test_four_elements_exact():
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
def test_size_is_two_to_the_n(n):
    assert len(powerset(list(range(n)))) == 2 ** n


@pytest.mark.parametrize("n", range(11))
def test_exact_output_for_various_sizes(n):
    items = list(range(n))
    assert powerset(items) == expected_powerset(items)


@pytest.mark.parametrize("n", [0, 1, 3, 6])
def test_subsets_are_unique(n):
    result = powerset(list(range(n)))
    assert len({frozenset(s) for s in result}) == 2 ** n


@pytest.mark.parametrize("n", [0, 1, 5])
def test_first_is_empty_and_last_is_full(n):
    items = list(range(n))
    result = powerset(items)
    assert result[0] == []
    assert result[-1] == items


@pytest.mark.parametrize("value", [0, None, False, "", (), []])
def test_single_falsy_element_is_kept(value):
    assert powerset([value]) == [[], [value]]


def test_falsy_elements_in_longer_list():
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


def test_nested_lists_are_not_flattened():
    assert powerset([[1, 2], [3]]) == [[], [[3]], [[1, 2]], [[1, 2], [3]]]


def test_element_identity_is_preserved():
    first = object()
    second = object()
    result = powerset([first, second])
    assert result[1][0] is second
    assert result[2][0] is first
    assert result[3][0] is first
    assert result[3][1] is second


@pytest.mark.parametrize("items", [[], [1], [3, 1, 2]])
def test_input_is_not_mutated(items):
    original = list(items)
    powerset(items)
    assert items == original


def test_result_and_subsets_are_lists():
    result = powerset([1, 2, 3])
    assert type(result) is list
    assert all(type(subset) is list for subset in result)


def test_full_subset_is_not_the_input_object():
    items = [1, 2, 3]
    result = powerset(items)
    assert result[-1] is not items


def test_subsets_are_distinct_objects():
    result = powerset([1, 2, 3])
    assert len({id(subset) for subset in result}) == len(result)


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
    items = ["x", "y"]
    expected = [[], ["y"], ["x"], ["x", "y"]]
    assert powerset(items) == expected
    assert powerset(items) == expected


@pytest.mark.parametrize("bad", [5, 1.5, True])
def test_truthy_non_iterable_raises_type_error(bad):
    with pytest.raises(TypeError):
        powerset(bad)
