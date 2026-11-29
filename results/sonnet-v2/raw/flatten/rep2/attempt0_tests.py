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
        ([[]], []),
        ([[], []], []),
        ([[[[]]]], []),
        ([[], [[], [[]]], []], []),
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        ([1, [2]], [1, 2]),
        ([[1], 2], [1, 2]),
        ([1, [2, [3, [4, [5]]]]], [1, 2, 3, 4, 5]),
        ([[[[[1], 2], 3], 4], 5], [1, 2, 3, 4, 5]),
        ([[], 1, [], 2, []], [1, 2]),
        ([3, [1, [2]], 0], [3, 1, 2, 0]),
        ([1, [1, [1]], 1], [1, 1, 1, 1]),
        ([[[[42]]]], [42]),
    ],
)
def test_flatten_values_and_order(arr, expected):
    assert list(flatten(arr)) == expected


@pytest.mark.parametrize(
    "item",
    [
        0,
        None,
        False,
        True,
        "",
        "a",
        "hello",
        b"bytes",
        (),
        (1, 2),
        (1, [2, 3]),
        {},
        {"a": 1},
        set(),
        frozenset({1, 2}),
        range(3),
        1.5,
    ],
)
@pytest.mark.parametrize("depth", [0, 1, 3])
def test_non_list_items_are_yielded_unchanged(item, depth):
    arr = [item]
    for _ in range(depth):
        arr = [arr]
    result = list(flatten(arr))
    assert len(result) == 1
    assert result[0] is item


def test_mixed_types_preserve_order_and_type():
    result = list(flatten([None, [False, [0, ""]], ("t",), [1.0, [True]]]))
    assert result == [None, False, 0, "", ("t",), 1.0, True]
    assert [type(v) for v in result] == [
        type(None), bool, int, str, tuple, float, bool
    ]


def test_object_identity_is_preserved():
    first = object()
    second = object()
    result = list(flatten([[first], [[second]]]))
    assert len(result) == 2
    assert result[0] is first
    assert result[1] is second


def test_generator_items_are_not_consumed():
    inner = (n for n in [1, 2])
    result = list(flatten([[inner]]))
    assert len(result) == 1
    assert result[0] is inner
    assert list(inner) == [1, 2]


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    arr = MyList([1, MyList([2, [3]]), [MyList([4])]])
    assert list(flatten(arr)) == [1, 2, 3, 4]


def test_repeated_sublist_without_cycle_is_expanded_each_time():
    shared = [1, 2]
    assert list(flatten([shared, [shared], shared])) == [1, 2, 1, 2, 1, 2]


def test_input_is_not_mutated():
    inner_most = [3]
    inner = [2, inner_most]
    arr = [1, inner, []]
    list(flatten(arr))
    assert arr == [1, [2, [3]], []]
    assert arr[1] is inner
    assert inner[1] is inner_most


def test_returns_generator():
    assert inspect.isgenerator(flatten([1, 2]))


def test_generator_yields_one_item_at_a_time():
    gen = flatten([[1], 2])
    assert next(gen) == 1
    assert next(gen) == 2
    with pytest.raises(StopIteration):
        next(gen)


def test_exhausted_generator_stays_empty():
    gen = flatten([1, [2]])
    assert list(gen) == [1, 2]
    assert list(gen) == []


def test_empty_input_raises_stop_iteration_immediately():
    with pytest.raises(StopIteration):
        next(flatten([]))


def test_items_are_produced_lazily():
    class Exploding(list):
        def __iter__(self):
            yield 1
            raise RuntimeError("consumed too far")

    gen = flatten([0, [Exploding()]])
    assert next(gen) == 0
    assert next(gen) == 1
    with pytest.raises(RuntimeError, match="consumed too far"):
        next(gen)


def test_separate_generators_are_independent():
    arr = [1, [2, 3]]
    first = flatten(arr)
    second = flatten(arr)
    assert next(first) == 1
    assert next(first) == 2
    assert next(second) == 1
    assert list(first) == [3]
    assert list(second) == [2, 3]


def test_deeply_nested_list():
    arr = [0]
    for level in range(1, 201):
        arr = [arr, level]
    assert list(flatten(arr)) == list(range(201))


def test_wide_list():
    arr = [[i, [i + 1]] for i in range(0, 10000, 2)]
    assert list(flatten(arr)) == list(range(10000))


@pytest.mark.parametrize("bad", [None, 5, 1.5, True])
def test_non_iterable_input_raises_type_error_on_iteration(bad):
    gen = flatten(bad)
    with pytest.raises(TypeError):
        next(gen)
