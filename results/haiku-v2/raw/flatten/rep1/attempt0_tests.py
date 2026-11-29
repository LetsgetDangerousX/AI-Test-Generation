import inspect
import types

import pytest

from flatten import flatten


# ---------- Basic behavior ----------

def test_returns_generator():
    result = flatten([1, 2])
    assert isinstance(result, types.GeneratorType)


def test_empty_list_yields_nothing():
    assert list(flatten([])) == []


def test_flat_list_unchanged():
    assert list(flatten([1, 2, 3])) == [1, 2, 3]


def test_spec_example():
    assert list(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]


def test_single_nested_list():
    assert list(flatten([[1, 2]])) == [1, 2]


def test_deeply_nested_single_element():
    assert list(flatten([[[[[7]]]]])) == [7]


def test_deep_nesting_order_preserved():
    assert list(flatten([1, [2, [3, [4, [5]]]], 6])) == [1, 2, 3, 4, 5, 6]


def test_mixed_nesting_levels_order():
    assert list(flatten([[1], 2, [[3, 4], 5], [[[6]]]])) == [1, 2, 3, 4, 5, 6]


# ---------- Empty list handling ----------

def test_only_empty_lists_yields_nothing():
    assert list(flatten([[], [], [[]]])) == []


def test_empty_lists_interleaved_are_skipped():
    assert list(flatten([1, [], 2, [[]], 3])) == [1, 2, 3]


def test_leading_and_trailing_empty_lists():
    assert list(flatten([[], 1, []])) == [1]


def test_nested_empty_in_nonempty():
    assert list(flatten([[[], [[]]], 9])) == [9]


# ---------- Non-list objects are yielded as-is ----------

@pytest.mark.parametrize(
    "value",
    [0, 1, -1, 3.14, "abc", "", b"bytes", None, True, False, (1, 2), {"k": "v"}, {1, 2}],
)
def test_non_list_scalar_yielded_unchanged(value):
    assert list(flatten([value])) == [value]


def test_tuple_is_not_flattened():
    t = (1, 2)
    out = list(flatten([t, [3]]))
    assert len(out) == 2
    assert out[0] is t
    assert out[1] == 3


def test_string_is_not_flattened_into_characters():
    assert list(flatten(["ab", ["cd"]])) == ["ab", "cd"]


def test_bytes_not_split():
    assert list(flatten([b"xy"])) == [b"xy"]


def test_none_elements_preserved():
    assert list(flatten([None, [None], [[None]]])) == [None, None, None]


def test_falsy_values_preserved():
    assert list(flatten([0, [False], [[""]], None, []])) == [0, False, "", None]


def test_identity_of_non_list_objects_preserved():
    obj = object()
    out = list(flatten([[obj]]))
    assert len(out) == 1
    assert out[0] is obj


def test_mutable_dict_identity_preserved():
    d = {"a": 1}
    out = list(flatten([[d]]))
    assert out[0] is d


# ---------- Duplicates and ordering ----------

def test_duplicates_preserved():
    assert list(flatten([[1, 1], [1], 1])) == [1, 1, 1, 1]


def test_order_is_depth_first_left_to_right():
    assert list(flatten([[1, [2, 3]], [4, [5, [6]]]])) == [1, 2, 3, 4, 5, 6]


def test_sibling_branches_not_reordered():
    assert list(flatten([["a", ["b"]], ["c"]])) == ["a", "b", "c"]


# ---------- Boundary and size ----------

def test_large_flat_list():
    data = list(range(10000))
    assert list(flatten(data)) == data


def test_large_nested_list():
    data = [[i] for i in range(5000)]
    assert list(flatten(data)) == list(range(5000))


def test_deep_recursion_moderate_depth():
    depth = 200
    nested = 42
    for _ in range(depth):
        nested = [nested]
    assert list(flatten(nested)) == [42]


def test_wide_and_deep_mix():
    data = [[[i, [i + 1]], i + 2] for i in range(0, 300, 3)]
    expected = []
    for i in range(0, 300, 3):
        expected.extend([i, i + 1, i + 2])
    assert list(flatten(data)) == expected


# ---------- Laziness and generator behavior ----------

def test_lazy_evaluation_does_not_consume_until_iterated():
    consumed = []

    def source():
        for item in [1, [2], 3]:
            consumed.append(item)
            yield item

    gen = flatten(source())
    assert consumed == []
    assert next(gen) == 1
    assert consumed == [1]


def test_generator_exhaustion():
    gen = flatten([1])
    assert next(gen) == 1
    with pytest.raises(StopIteration):
        next(gen)


def test_iterating_twice_on_same_generator_yields_nothing_second_time():
    gen = flatten([1, 2])
    assert list(gen) == [1, 2]
    assert list(gen) == []


def test_each_call_returns_independent_generator():
    data = [[1], 2]
    g1 = flatten(data)
    g2 = flatten(data)
    assert next(g1) == 1
    assert next(g2) == 1
    assert list(g1) == [2]
    assert list(g2) == [2]


def test_does_not_mutate_input():
    data = [[1, [2]], 3]
    snapshot = [[1, [2]], 3]
    list(flatten(data))
    assert data == snapshot
    assert data[0] == [1, [2]]


def test_input_is_not_consumed_destructively():
    inner = [1, 2]
    data = [inner]
    list(flatten(data))
    assert inner == [1, 2]


# ---------- Shared (non-cyclic) references ----------

def test_shared_sublist_reference_yielded_each_time():
    shared = [1, 2]
    assert list(flatten([shared, shared])) == [1, 2, 1, 2]


def test_shared_sublist_in_different_positions():
    shared = [9]
    assert list(flatten([[shared], shared, [[shared]]])) == [9, 9, 9]


# ---------- Error conditions ----------

def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        list(flatten(None))


def test_integer_input_raises_type_error():
    with pytest.raises(TypeError):
        list(flatten(5))


def test_string_input_iterates_characters():
    # Strings are iterable and not lists, so each character is yielded.
    assert list(flatten("ab")) == ["a", "b"]


def test_non_iterable_nested_is_yielded_not_raised():
    obj = 3.5
    assert list(flatten([[obj]])) == [3.5]


def test_error_from_inside_iterable_propagates():
    def bad():
        yield 1
        raise ValueError("boom")

    gen = flatten([[bad()]])
    # The inner generator object is not a list, so it is yielded, not iterated.
    out = list(gen)
    assert len(out) == 1
    assert inspect.isgenerator(out[0])
    out[0].close()


def test_exception_in_generator_input_propagates():
    def bad_source():
        yield 1
        raise RuntimeError("fail")

    gen = flatten(bad_source())
    assert next(gen) == 1
    with pytest.raises(RuntimeError, match="fail"):
        next(gen)


# ---------- Tuple/dict nested in lists ----------

def test_tuples_containing_lists_not_recursed():
    inner = [1, 2]
    out = list(flatten([(inner,)]))
    assert len(out) == 1
    assert out[0] == (inner,)


def test_dict_values_not_flattened():
    out = list(flatten([{"a": [1, 2]}]))
    assert out == [{"a": [1, 2]}]


# ---------- Parametrized structural cases ----------

@pytest.mark.parametrize(
    "nested, expected",
    [
        ([], []),
        ([[]], []),
        ([1], [1]),
        ([[1]], [1]),
        ([1, [2]], [1, 2]),
        ([[1], [2], [3]], [1, 2, 3]),
        ([[[1, 2], 3], 4], [1, 2, 3, 4]),
        ([[], [1, [], [2]], []], [1, 2]),
        (["a", ["b", ["c", ["d"]]]], ["a", "b", "c", "d"]),
        ([0, [0, [0]]], [0, 0, 0]),
        ([[None], [[True]]], [None, True]),
    ],
)
def test_parametrized_structures(nested, expected):
    assert list(flatten(nested)) == expected


@pytest.mark.parametrize("depth", [1, 2, 5, 10, 50])
def test_uniform_depth_wrapping(depth):
    value = "x"
    for _ in range(depth):
        value = [value]
    assert list(flatten(value)) == ["x"]


@pytest.mark.parametrize("count", [0, 1, 2, 10])
def test_count_of_empty_lists_does_not_affect_output(count):
    data = [[] for _ in range(count)] + [1, 2]
    assert list(flatten(data)) == [1, 2]
