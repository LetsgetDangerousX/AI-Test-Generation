import inspect

import pytest

from flatten import flatten


@pytest.mark.parametrize(
    "arr, expected",
    [
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        ([], []),
        ([[]], []),
        ([[], [], []], []),
        ([[[[]]], [[], [[]]]], []),
        ([1], [1]),
        ([1, 2, 3], [1, 2, 3]),
        ([[1]], [1]),
        ([[[[[1]]]]], [1]),
        ([[1, 2], [3, 4]], [1, 2, 3, 4]),
        ([1, [2, [3, [4, [5]]]]], [1, 2, 3, 4, 5]),
        ([[[[[1], 2], 3], 4], 5], [1, 2, 3, 4, 5]),
        ([[], 1, [], 2, []], [1, 2]),
        ([3, [1, [2]], 0], [3, 1, 2, 0]),
        ([1, [1, [1]], 1], [1, 1, 1, 1]),
        ([[1, 2], 3, [4, [5, 6], 7], 8], [1, 2, 3, 4, 5, 6, 7, 8]),
    ],
)
def test_flatten_values(arr, expected):
    assert list(flatten(arr)) == expected


@pytest.mark.parametrize("value", [0, None, False, "", 0.0])
def test_falsy_scalars_are_preserved(value):
    result = list(flatten([value, [value, [value]]]))
    assert len(result) == 3
    assert all(item is value for item in result)


@pytest.mark.parametrize(
    "value",
    [
        "abc",
        "a",
        b"abc",
        bytearray(b"xy"),
        (1, 2),
        (),
        ([1], [2]),
        {1, 2},
        frozenset({3}),
        {"a": [1]},
        range(3),
    ],
)
def test_non_list_iterables_are_not_flattened(value):
    result = list(flatten([[value]]))
    assert len(result) == 1
    assert result[0] is value


def test_generator_object_element_is_yielded_unconsumed():
    inner = (i for i in [1, 2])
    result = list(flatten([inner]))
    assert len(result) == 1
    assert result[0] is inner
    assert list(inner) == [1, 2]


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    assert list(flatten([MyList([1, MyList([2])]), 3])) == [1, 2, 3]


def test_object_identity_is_preserved():
    first = object()
    second = object()
    result = list(flatten([[first], [[second]]]))
    assert len(result) == 2
    assert result[0] is first
    assert result[1] is second


def test_mixed_types_keep_order():
    arr = ["ab", [1.5, (2, [3])], [None, [True]]]
    assert list(flatten(arr)) == ["ab", 1.5, (2, [3]), None, True]


def test_repeated_sublist_is_expanded_each_time():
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


def test_values_are_yielded_one_at_a_time():
    gen = flatten([[1, [2]], 3])
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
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
    assert next(first) == 2
    assert next(second) == 1
    assert list(first) == [3]
    assert list(second) == [2, 3]


def test_large_flat_list():
    assert list(flatten(list(range(10000)))) == list(range(10000))


def test_many_sublists():
    arr = [[i, [i + 1]] for i in range(0, 2000, 2)]
    assert list(flatten(arr)) == list(range(2000))


def test_deeply_nested_list():
    arr = [0]
    for i in range(1, 101):
        arr = [arr, i]
    assert list(flatten(arr)) == list(range(101))


@pytest.mark.parametrize("bad_input", [5, None, 1.5])
def test_non_iterable_input_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        list(flatten(bad_input))
