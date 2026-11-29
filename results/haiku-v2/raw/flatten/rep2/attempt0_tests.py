import copy
import inspect
import types

import pytest

from flatten import flatten


# ---------------------------------------------------------------------------
# Normal cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "data, expected",
    [
        ([1, 2, 3], [1, 2, 3]),
        ([[1], [2], [3]], [1, 2, 3]),
        ([[1, 2], [3, 4]], [1, 2, 3, 4]),
        ([1, [2, [3, [4]]]], [1, 2, 3, 4]),
        ([[[[1]]]], [1]),
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        (["a", ["b", ["c"]]], ["a", "b", "c"]),
    ],
    ids=[
        "flat",
        "one-level-sublists",
        "two-sublists",
        "increasing-depth",
        "single-deep-leaf",
        "spec-example",
        "strings-as-leaves",
    ],
)
def test_flattens_nested_lists(data, expected):
    assert list(flatten(data)) == expected


@pytest.mark.parametrize(
    "data",
    [
        [],
        [[]],
        [[], [[]], [[], []]],
        [[[], [[]]], []],
    ],
    ids=["empty", "single-empty-sublist", "only-empty-nests", "deep-empty-nests"],
)
def test_only_empty_lists_yield_nothing(data):
    assert list(flatten(data)) == []


def test_empty_sublists_between_values_are_skipped():
    assert list(flatten([[], 1, [], [2], [], [[]], 3, []])) == [1, 2, 3]


def test_order_is_depth_first_left_to_right():
    data = [1, [2, [3, 4], 5], 6, [[7], 8]]
    assert list(flatten(data)) == [1, 2, 3, 4, 5, 6, 7, 8]


# ---------------------------------------------------------------------------
# Non-list leaves are yielded as-is
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "data, expected",
    [
        ([None], [None]),
        ([[None]], [None]),
        ([0, False, ""], [0, False, ""]),
        ([(1, [2])], [(1, [2])]),
        ([{"a": [1]}], [{"a": [1]}]),
        ([b"xy", [b"z"]], [b"xy", b"z"]),
        ([{1, 2}], [{1, 2}]),
        (["ab", ["cd"]], ["ab", "cd"]),
    ],
    ids=[
        "none-top",
        "none-nested",
        "falsy-values",
        "tuple-not-flattened",
        "dict-not-flattened",
        "bytes-not-split",
        "set-not-flattened",
        "strings-not-split",
    ],
)
def test_non_list_leaves_are_kept_whole(data, expected):
    assert list(flatten(data)) == expected


def test_bool_and_int_types_are_preserved():
    out = list(flatten([[True], [1], False, 0]))
    assert [type(v) for v in out] == [bool, int, bool, int]
    assert out == [True, 1, False, 0]


def test_leaf_objects_are_same_identity():
    obj = object()
    out = list(flatten([[obj]]))
    assert len(out) == 1
    assert out[0] is obj


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    assert list(flatten([MyList([1, MyList([2])]), 3])) == [1, 2, 3]


# ---------------------------------------------------------------------------
# Shared references (not cycles) and input mutation
# ---------------------------------------------------------------------------

def test_shared_sublist_reference_is_yielded_each_time():
    shared = [1, 2]
    assert list(flatten([shared, [shared], shared])) == [1, 2, 1, 2, 1, 2]


def test_same_leaf_object_repeated_is_yielded_each_time():
    obj = object()
    out = list(flatten([obj, [obj], [[obj]]]))
    assert len(out) == 3
    assert all(v is obj for v in out)


def test_input_is_not_mutated():
    data = [[1, [2]], 3, []]
    snapshot = copy.deepcopy(data)
    list(flatten(data))
    assert data == snapshot
    assert isinstance(data[0], list)
    assert isinstance(data[0][1], list)


def test_repeated_calls_give_same_result():
    data = [[1, [2]], [3]]
    assert list(flatten(data)) == list(flatten(data)) == [1, 2, 3]


# ---------------------------------------------------------------------------
# Generator behavior
# ---------------------------------------------------------------------------

def test_returns_a_generator():
    gen = flatten([1, [2]])
    assert inspect.isgenerator(gen)
    assert isinstance(gen, types.GeneratorType)


def test_generator_is_its_own_iterator():
    gen = flatten([1])
    assert iter(gen) is gen


def test_generator_is_lazy_and_yields_incrementally():
    gen = flatten([1, [2, 3], 4])
    assert next(gen) == 1
    assert next(gen) == 2
    assert list(gen) == [3, 4]


def test_exhausted_generator_raises_stop_iteration():
    gen = flatten([[1]])
    assert list(gen) == [1]
    with pytest.raises(StopIteration):
        next(gen)


def test_calling_does_not_iterate_input_eagerly():
    # Creating the generator must not touch the input; errors surface on iteration.
    gen = flatten(None)
    assert inspect.isgenerator(gen)
    with pytest.raises(TypeError):
        next(gen)


# ---------------------------------------------------------------------------
# Error conditions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "bad",
    [None, 5, 3.14, object()],
    ids=["none", "int", "float", "object"],
)
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        list(flatten(bad))


# ---------------------------------------------------------------------------
# Boundary and stress cases
# ---------------------------------------------------------------------------

def test_very_deep_nesting():
    nested = 7
    for _ in range(200):
        nested = [nested]
    assert list(flatten([nested])) == [7]


def test_very_wide_flat_input():
    data = list(range(100000))
    assert list(flatten(data)) == data


def test_many_single_element_sublists():
    data = [[i] for i in range(10000)]
    assert list(flatten(data)) == list(range(10000))


def test_alternating_empty_and_values_at_scale():
    data = []
    expected = []
    for i in range(5000):
        data.append([])
        data.append([i])
        expected.append(i)
    assert list(flatten(data)) == expected
