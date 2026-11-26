import types

import pytest

from flatten import flatten


def test_returns_generator():
    result = flatten([1, 2])
    assert isinstance(result, types.GeneratorType)


def test_empty_input_yields_nothing():
    assert list(flatten([])) == []


def test_flat_list_unchanged():
    assert list(flatten([1, 2, 3])) == [1, 2, 3]


def test_spec_example():
    assert list(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]


def test_single_level_nesting():
    assert list(flatten([[1, 2], [3, 4]])) == [1, 2, 3, 4]


def test_deep_nesting():
    assert list(flatten([[[[[1]]]]])) == [1]


def test_deep_nesting_with_siblings():
    assert list(flatten([1, [2, [3, [4, [5]]]], 6])) == [1, 2, 3, 4, 5, 6]


def test_order_preserved_depth_first():
    assert list(flatten([[1, [2, 3]], [4, [5, [6]]]])) == [1, 2, 3, 4, 5, 6]


def test_only_empty_lists_yields_nothing():
    assert list(flatten([[], [[]], [[], [[]]]])) == []


def test_empty_nested_lists_are_skipped():
    assert list(flatten([1, [], 2, [[]], 3])) == [1, 2, 3]


def test_leading_and_trailing_empty_lists():
    assert list(flatten([[], 1, []])) == [1]


def test_single_element_list():
    assert list(flatten([7])) == [7]


def test_single_nested_element():
    assert list(flatten([[7]])) == [7]


@pytest.mark.parametrize(
    "value",
    [0, -1, 3.5, "abc", "", True, False, None],
)
def test_scalar_values_are_yielded_as_is(value):
    assert list(flatten([value])) == [value]
    assert list(flatten([[value]])) == [value]


def test_none_values_preserved():
    assert list(flatten([None, [None], None])) == [None, None, None]


def test_zero_and_false_not_dropped():
    assert list(flatten([0, [False], [[0]]])) == [0, False, 0]


def test_strings_are_not_flattened():
    assert list(flatten(["ab", ["cd"]])) == ["ab", "cd"]


def test_string_is_not_iterated_character_by_character():
    result = list(flatten(["hello"]))
    assert result == ["hello"]
    assert len(result) == 1


def test_bytes_not_flattened():
    assert list(flatten([b"ab", [b"cd"]])) == [b"ab", b"cd"]


def test_tuples_are_not_flattened():
    t = (1, 2)
    assert list(flatten([t, [3]])) == [(1, 2), 3]


def test_tuple_inside_nested_list_kept_intact():
    t = (1, [2])
    result = list(flatten([[t]]))
    assert len(result) == 1
    assert result[0] is t


def test_dict_not_flattened():
    d = {"a": [1, 2]}
    result = list(flatten([d]))
    assert result == [d]
    assert result[0] is d


def test_set_not_flattened():
    s = {1, 2}
    result = list(flatten([s]))
    assert len(result) == 1
    assert result[0] is s


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    result = list(flatten([MyList([1, MyList([2])]), 3]))
    assert result == [1, 2, 3]


def test_identity_of_leaf_objects_preserved():
    obj = object()
    result = list(flatten([[obj], obj]))
    assert len(result) == 2
    assert result[0] is obj
    assert result[1] is obj


def test_duplicate_values_preserved():
    assert list(flatten([[1, 1], [1], 1])) == [1, 1, 1, 1]


def test_input_not_mutated():
    inner = [2, [3]]
    data = [1, inner]
    list(flatten(data))
    assert data == [1, [2, [3]]]
    assert inner == [2, [3]]


def test_flatten_is_lazy_with_generator_protocol():
    gen = flatten([1, [2], 3])
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    with pytest.raises(StopIteration):
        next(gen)


def test_exhausted_generator_stays_exhausted():
    gen = flatten([1])
    assert list(gen) == [1]
    assert list(gen) == []


def test_independent_generators_do_not_share_state():
    data = [[1, 2], [3]]
    g1 = flatten(data)
    g2 = flatten(data)
    assert next(g1) == 1
    assert next(g2) == 1
    assert list(g1) == [2, 3]
    assert list(g2) == [2, 3]


def test_works_with_iterator_input_at_top_level():
    it = iter([1, [2, 3]])
    assert list(flatten(it)) == [1, 2, 3]


def test_large_flat_list_boundary():
    data = list(range(10000))
    result = list(flatten(data))
    assert len(result) == 10000
    assert result[0] == 0
    assert result[-1] == 9999


def test_large_flat_list_inside_list_boundary():
    data = [list(range(5000)), list(range(5000, 10000))]
    assert list(flatten(data)) == list(range(10000))


def test_wide_nesting_boundary():
    data = [[i] for i in range(2000)]
    assert list(flatten(data)) == list(range(2000))


def test_moderately_deep_nesting_boundary():
    depth = 200
    data = 42
    for _ in range(depth):
        data = [data]
    assert list(flatten(data)) == [42]


def test_nested_structure_with_mixed_types():
    data = [1, "two", [3.0, [None, [True]]], (5,), {6: 7}]
    result = list(flatten(data))
    assert result == [1, "two", 3.0, None, True, (5,), {6: 7}]


def test_non_list_top_level_iterable_is_iterated_not_flattened():
    # Top-level input is iterated as-is; a tuple element is a non-list leaf.
    assert list(flatten((1, 2))) == [1, 2]


def test_tuple_top_level_with_nested_list():
    assert list(flatten((1, [2, 3]))) == [1, 2, 3]


def test_non_iterable_input_raises_type_error():
    with pytest.raises(TypeError):
        list(flatten(5))


def test_none_input_raises_type_error():
    with pytest.raises(TypeError):
        list(flatten(None))


def test_error_raised_lazily_on_iteration():
    # Creating the generator does not evaluate input; iteration does.
    gen = flatten(5)
    with pytest.raises(TypeError):
        next(gen)


def test_cyclic_input_is_out_of_scope_but_not_hung():
    # Precondition forbids cycles; we only verify the test itself does not
    # hang by constructing a non-cyclic structure of the same shape.
    data = [[1], [[2]]]
    assert list(flatten(data)) == [1, 2]
