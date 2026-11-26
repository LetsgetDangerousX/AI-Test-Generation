import copy
import inspect
import types

import pytest

from flatten import flatten


def fl(arr):
    return list(flatten(arr))


# ---------- Normal cases ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([1, 2, 3], [1, 2, 3]),
        ([[1], [2], [3]], [1, 2, 3]),
        ([1, [2, [3, [4, [5]]]]], [1, 2, 3, 4, 5]),
        ([[[[1]]]], [1]),
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        ([[3, [2]], 1], [3, 2, 1]),
        ([[1, 2], 3, [4, [5, 6]], 7], [1, 2, 3, 4, 5, 6, 7]),
    ],
    ids=[
        "flat",
        "one-level-each",
        "progressive-depth",
        "single-deep-element",
        "spec-example",
        "order-preserved-reversed",
        "mixed-depths",
    ],
)
def test_flattens_expected_values(arr, expected):
    assert fl(arr) == expected


# ---------- Empty and boundary cases ----------

@pytest.mark.parametrize(
    "arr",
    [
        [],
        [[]],
        [[], [[]], [[], []]],
        [[[[]]]],
        [[], [], []],
    ],
    ids=["empty", "one-empty-sublist", "nested-empties", "deep-empty", "many-empties"],
)
def test_only_empty_lists_yield_nothing(arr):
    assert fl(arr) == []


def test_empty_input_yields_nothing_and_is_generator():
    gen = flatten([])
    assert isinstance(gen, types.GeneratorType)
    assert list(gen) == []


def test_single_non_list_element():
    assert fl([42]) == [42]


def test_single_element_wrapped_in_empties():
    assert fl([[], [5], []]) == [5]


def test_empties_between_values_are_skipped():
    assert fl([[], 1, [[], [2]], [], 3]) == [1, 2, 3]


# ---------- Falsy and special non-list values are preserved as-is ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([None, [None]], [None, None]),
        ([0, [False, [0.0]]], [0, False, 0.0]),
        ([[""], ""], [""]),
        (["ab", ["cd"]], ["ab", "cd"]),
        ([b"ab", [b""]], [b"ab", b""]),
        ([(1, 2), [3]], [(1, 2), 3]),
        ([(), [()]], [(), ()]),
        ([{"a": 1}, [{}]], [{"a": 1}, {}]),
        ([{1, 2}, [frozenset()]], [{1, 2}, frozenset()]),
    ],
    ids=[
        "none",
        "falsy-numbers",
        "empty-string",
        "strings-not-split",
        "bytes",
        "tuples-not-flattened",
        "empty-tuples",
        "dicts",
        "sets",
    ],
)
def test_non_list_values_are_yielded_unchanged(arr, expected):
    assert fl(arr) == expected


def test_yielded_objects_are_same_identity():
    obj = object()
    result = fl([[obj]])
    assert len(result) == 1
    assert result[0] is obj


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    assert fl([MyList([1, [2]]), 3]) == [1, 2, 3]


def test_nested_list_subclass_is_flattened():
    class MyList(list):
        pass

    assert fl([[MyList([MyList([4])])]]) == [4]


# ---------- Sharing and repetition ----------

def test_shared_reference_appears_each_time():
    shared = [1, 2]
    assert fl([shared, shared]) == [1, 2, 1, 2]


def test_repeated_values_are_not_deduplicated():
    assert fl([1, [1, [1]], 1]) == [1, 1, 1, 1]


def test_shared_nested_reference_at_depth():
    inner = [[9]]
    assert fl([inner, [inner]]) == [9, 9]


# ---------- Input is not mutated ----------

def test_input_not_mutated():
    data = [[1, [2, []]], 3, [[4]]]
    snapshot = copy.deepcopy(data)
    fl(data)
    assert data == snapshot


def test_input_not_mutated_with_mixed_values():
    data = [None, "s", (1,), {"k": [1]}, [[]]]
    snapshot = copy.deepcopy(data)
    fl(data)
    assert data == snapshot


# ---------- Generator behaviour ----------

def test_returns_generator_object():
    gen = flatten([[1], 2])
    assert isinstance(gen, types.GeneratorType)
    assert inspect.isgenerator(gen)


def test_generator_is_its_own_iterator():
    gen = flatten([1])
    assert iter(gen) is gen


def test_generator_yields_lazily_one_at_a_time():
    gen = flatten([[1, 2], 3])
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    with pytest.raises(StopIteration):
        next(gen)


def test_generator_exhausted_after_one_pass():
    gen = flatten([[1], 2])
    assert list(gen) == [1, 2]
    assert list(gen) == []


def test_each_call_creates_independent_generator():
    data = [[1], 2]
    g1 = flatten(data)
    g2 = flatten(data)
    assert next(g1) == 1
    assert next(g2) == 1
    assert list(g1) == [2]
    assert list(g2) == [2]


def test_flatten_call_alone_does_not_consume_input():
    data = [[1, [2]], 3]
    snapshot = copy.deepcopy(data)
    gen = flatten(data)
    assert data == snapshot
    assert list(gen) == [1, 2, 3]


# ---------- Error conditions ----------

@pytest.mark.parametrize(
    "bad",
    [5, 0, 3.5, None, True, object()],
    ids=["int", "zero", "float", "none", "bool", "object"],
)
def test_non_iterable_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        list(flatten(bad))


def test_non_iterable_nested_in_list_is_yielded_not_error():
    # Only list instances are recursed into; other non-iterables are plain values.
    assert fl([1, [None], 2]) == [1, None, 2]


# ---------- Stress and depth ----------

def test_deep_nesting_200_levels():
    x = 7
    for _ in range(200):
        x = [x]
    assert fl(x) == [7]


def test_deep_nesting_with_siblings_preserves_order():
    x = [0]
    for i in range(1, 150):
        x = [i, x]
    expected = list(range(149, -1, -1))
    assert fl(x) == expected


def test_wide_flat_list_10000_elements():
    data = list(range(10000))
    assert fl(data) == data


def test_wide_nested_list_5000_sublists():
    data = [[i] for i in range(5000)]
    assert fl(data) == list(range(5000))


def test_wide_nesting_with_empties_interleaved():
    data = []
    for i in range(1000):
        data.append([])
        data.append([i, []])
    assert fl(data) == list(range(1000))
