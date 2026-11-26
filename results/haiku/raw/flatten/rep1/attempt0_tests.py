import types

import pytest

from flatten import flatten


class ListSubclass(list):
    pass


def _build_nested(depth, leaf):
    value = leaf
    for _ in range(depth):
        value = [value]
    return value


# ---------- Basic behavior ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([], []),
        ([1], [1]),
        ([1, 2, 3], [1, 2, 3]),
        ([[]], []),
        ([[], []], []),
        ([[[]]], []),
        ([[], [[]], [[], []]], []),
        ([[1]], [1]),
        ([1, [2]], [1, 2]),
        ([[1], 2], [1, 2]),
        ([[1, 2], [3, 4], [5, 6]], [1, 2, 3, 4, 5, 6]),
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        ([1, [2, [3, [4, [5]]]]], [1, 2, 3, 4, 5]),
        ([[[[[1]]]]], [1]),
        ([[], 1, [], [2, []], []], [1, 2]),
        ([[[1, 2], 3], 4, [[5], [6, [7]]]], [1, 2, 3, 4, 5, 6, 7]),
    ],
)
def test_flatten_produces_expected_sequence(arr, expected):
    assert list(flatten(arr)) == expected


def test_spec_example():
    assert list(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]


# ---------- Return type and laziness ----------

def test_returns_generator_object():
    result = flatten([1, [2]])
    assert isinstance(result, types.GeneratorType)


def test_generator_is_its_own_iterator():
    result = flatten([1, [2]])
    assert iter(result) is result


def test_calling_flatten_does_not_consume_input_eagerly():
    seen = []

    def source():
        for i in range(3):
            seen.append(i)
            yield i

    g = flatten(source())
    assert seen == []
    assert next(g) == 0
    assert seen == [0]


def test_non_iterable_input_raises_only_on_iteration():
    g = flatten(5)
    assert isinstance(g, types.GeneratorType)
    with pytest.raises(TypeError):
        list(g)


def test_none_input_raises_type_error_on_iteration():
    with pytest.raises(TypeError):
        list(flatten(None))


def test_partial_consumption_then_exhaustion():
    g = flatten([[1, 2], 3])
    assert next(g) == 1
    assert next(g) == 2
    assert next(g) == 3
    with pytest.raises(StopIteration):
        next(g)


def test_exhausted_generator_stays_exhausted():
    g = flatten([1])
    assert list(g) == [1]
    assert list(g) == []
    with pytest.raises(StopIteration):
        next(g)


def test_independent_generators_from_same_input():
    data = [[1, 2], [3, [4]], 5]
    g1 = flatten(data)
    g2 = flatten(data)
    assert next(g1) == 1
    assert list(g2) == [1, 2, 3, 4, 5]
    assert list(g1) == [2, 3, 4, 5]


def test_repeated_calls_give_same_result():
    data = [[1, [2, 3]], [4], [[5]]]
    assert list(flatten(data)) == list(flatten(data)) == [1, 2, 3, 4, 5]


# ---------- Element types that must NOT be flattened ----------

def test_tuple_elements_are_not_flattened():
    assert list(flatten([(1, 2), [3]])) == [(1, 2), 3]


def test_tuple_containing_list_is_kept_intact():
    inner = [1]
    result = list(flatten([([1],), [2]]))
    assert result == [([1],), 2]
    assert result[0][0] is not inner  # sanity: separate object from the test's own variable


def test_string_elements_are_not_flattened():
    assert list(flatten([["ab"], "cd"])) == ["ab", "cd"]


def test_empty_string_element_is_kept():
    assert list(flatten([[""], []])) == [""]


def test_bytes_elements_are_not_flattened():
    assert list(flatten([[b"xy"], b"z"])) == [b"xy", b"z"]


def test_dict_elements_are_kept_with_inner_lists_intact():
    d = {"a": [1, 2]}
    result = list(flatten([[d]]))
    assert result == [{"a": [1, 2]}]
    assert result[0] is d


def test_set_elements_are_not_flattened():
    assert list(flatten([[{1, 2}]])) == [{1, 2}]


def test_range_elements_are_not_flattened():
    assert list(flatten([range(2), [range(3, 5)]])) == [range(0, 2), range(3, 5)]


def test_list_subclass_is_flattened():
    assert list(flatten([ListSubclass([1, 2]), 3])) == [1, 2, 3]


def test_nested_list_subclass_is_flattened():
    assert list(flatten([[ListSubclass([ListSubclass([4])])]])) == [4]


# ---------- Falsy and special values ----------

@pytest.mark.parametrize(
    "arr, expected",
    [
        ([0, [None], [False], [""], [0.0], [[]], [0]], [0, None, False, "", 0.0, 0]),
        ([[None, None], [None]], [None, None, None]),
        ([[False, True], [0, 1]], [False, True, 0, 1]),
    ],
)
def test_falsy_values_are_preserved(arr, expected):
    assert list(flatten(arr)) == expected


def test_falsy_values_keep_their_types():
    result = list(flatten([0, [None], [False], [""], [0.0], [[]], [0]]))
    assert [type(x) for x in result] == [int, type(None), bool, str, float, int]


def test_bool_and_int_are_not_coerced():
    result = list(flatten([[True], [1]]))
    assert type(result[0]) is bool
    assert type(result[1]) is int


def test_none_elements_are_yielded():
    assert list(flatten([[None], None])) == [None, None]


# ---------- Identity and mutation ----------

def test_leaf_objects_keep_identity():
    sentinel = object()
    result = list(flatten([[sentinel], [[sentinel]]]))
    assert len(result) == 2
    assert result[0] is sentinel
    assert result[1] is sentinel


def test_input_is_not_mutated():
    data = [[1, [2]], 3, [[4], []]]
    snapshot = [[1, [2]], 3, [[4], []]]
    list(flatten(data))
    assert data == snapshot
    assert data[0] == [1, [2]]
    assert data[2] == [[4], []]


def test_output_contains_no_lists():
    result = list(flatten([[1, [2, [3]]], [4], [[5, []]]]))
    assert all(not isinstance(x, list) for x in result)


def test_shared_sublist_is_yielded_each_time():
    shared = [1, 2]
    result = list(flatten([shared, shared]))
    assert result == [1, 2, 1, 2]
    assert shared == [1, 2]


def test_shared_sublist_nested_in_multiple_places():
    shared = [[3]]
    assert list(flatten([shared, [shared], 4])) == [3, 3, 4]


# ---------- Boundary and size cases ----------

@pytest.mark.parametrize("depth", [1, 2, 10, 100])
def test_deep_nesting_single_leaf(depth):
    assert list(flatten(_build_nested(depth, 7))) == [7]


@pytest.mark.parametrize("depth", [1, 5, 50])
def test_deep_nesting_with_empty_leaf_yields_nothing(depth):
    assert list(flatten(_build_nested(depth, []))) == []


def test_flat_large_input():
    data = list(range(10000))
    assert list(flatten(data)) == data


def test_wide_nesting_preserves_order():
    data = [[i] for i in range(10000)]
    assert list(flatten(data)) == list(range(10000))


def test_many_empty_lists_between_values():
    data = [[] for _ in range(1000)] + [1] + [[] for _ in range(1000)] + [2]
    assert list(flatten(data)) == [1, 2]


def test_order_preserved_in_mixed_structure():
    data = [9, [8, [7, [6]], 5], [], [[4, 3]], 2, [[[1]]]]
    assert list(flatten(data)) == [9, 8, 7, 6, 5, 4, 3, 2, 1]


def test_single_empty_list_input():
    assert list(flatten([])) == []


def test_only_empty_nested_lists_input():
    assert list(flatten([[], [[]], [[], [[], []]]])) == []
