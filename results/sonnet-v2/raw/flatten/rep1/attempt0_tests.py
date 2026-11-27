import inspect

import pytest

from flatten import flatten


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([1, 2, 3], [1, 2, 3]),
        ([[1]], [1]),
        ([[1, 2, 3]], [1, 2, 3]),
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        ([1, [2, [3, [4, [5]]]]], [1, 2, 3, 4, 5]),
        ([[[[[1], 2], 3], 4], 5], [1, 2, 3, 4, 5]),
        ([[1, 2], [3, 4], [5, 6]], [1, 2, 3, 4, 5, 6]),
        ([1, [2], 3, [4], 5], [1, 2, 3, 4, 5]),
        ([3, [1, [2]], 0], [3, 1, 2, 0]),
        ([1, [1, [1]], 1], [1, 1, 1, 1]),
    ],
)
def test_flattens_in_order(arr, expected):
    assert list(flatten(arr)) == expected


@pytest.mark.parametrize(
    "arr",
    [
        [[]],
        [[], []],
        [[[]]],
        [[], [[], [[]]], []],
    ],
)
def test_only_empty_lists_yield_nothing(arr):
    assert list(flatten(arr)) == []


def test_empty_list_does_not_stop_later_elements():
    assert list(flatten([[], 1, [[]], 2, []])) == [1, 2]


@pytest.mark.parametrize(
    "value",
    [
        None,
        0,
        False,
        True,
        2.5,
        "",
        "a",
        "hello",
        b"bytes",
        (),
        (1, [2]),
        {},
        {"a": [1]},
        frozenset([1, 2]),
        range(3),
    ],
)
def test_non_list_objects_are_yielded_unchanged(value):
    result = list(flatten([[value]]))
    assert len(result) == 1
    assert result[0] is value


def test_falsy_values_are_preserved_with_types():
    result = list(flatten([0, [None, [False]], "", [()]]))
    assert result == [0, None, False, "", ()]
    assert [type(x) for x in result] == [int, type(None), bool, str, tuple]


def test_strings_are_not_split():
    assert list(flatten(["abc", ["de", ["f"]]])) == ["abc", "de", "f"]


def test_set_is_not_flattened():
    assert list(flatten([{1, 2}])) == [{1, 2}]


def test_generator_element_is_not_consumed():
    inner = (i for i in range(3))
    result = list(flatten([inner]))
    assert result[0] is inner
    assert list(inner) == [0, 1, 2]


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    assert list(flatten([MyList([1, MyList([2])]), 3])) == [1, 2, 3]


def test_repeated_sublist_without_cycle():
    shared = [1, 2]
    assert list(flatten([shared, [shared], shared])) == [1, 2, 1, 2, 1, 2]


def test_input_is_not_mutated():
    inner = [2, [3]]
    arr = [1, inner, []]
    list(flatten(arr))
    assert arr == [1, [2, [3]], []]
    assert arr[1] is inner


def test_returns_generator():
    assert inspect.isgenerator(flatten([1, 2]))


def test_values_can_be_pulled_one_at_a_time():
    gen = flatten([[1], 2])
    assert next(gen) == 1
    assert next(gen) == 2
    with pytest.raises(StopIteration):
        next(gen)


def test_exhausted_generator_stays_empty():
    gen = flatten([1, [2]])
    assert list(gen) == [1, 2]
    assert list(gen) == []


def test_separate_calls_are_independent():
    arr = [1, [2, 3]]
    first = flatten(arr)
    second = flatten(arr)
    assert next(first) == 1
    assert list(second) == [1, 2, 3]
    assert list(first) == [2, 3]


def test_deeply_nested_list():
    arr = [0]
    for i in range(1, 101):
        arr = [arr, i]
    assert list(flatten(arr)) == list(range(101))


def test_wide_list():
    arr = [[i] for i in range(1000)]
    assert list(flatten(arr)) == list(range(1000))


@pytest.mark.parametrize("bad", [5, None, 2.5])
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        list(flatten(bad))
