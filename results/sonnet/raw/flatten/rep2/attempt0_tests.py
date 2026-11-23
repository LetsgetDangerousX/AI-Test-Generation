import types
import pytest
from flatten import flatten


def test_returns_generator():
    assert isinstance(flatten([1]), types.GeneratorType)


def test_spec_example():
    assert list(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]


def test_empty_list():
    assert list(flatten([])) == []


def test_flat_list():
    assert list(flatten([1, 2, 3])) == [1, 2, 3]


def test_only_empty_nested():
    assert list(flatten([[], [[]], [[], []]])) == []


def test_single_deep_nesting():
    assert list(flatten([[[[[7]]]]])) == [7]


def test_order_preserved():
    assert list(flatten([3, [1, [2]], 0])) == [3, 1, 2, 0]


def test_strings_not_split():
    assert list(flatten(["ab", ["cd", ["e"]]])) == ["ab", "cd", "e"]


def test_empty_string_kept():
    assert list(flatten(["", [""]])) == ["", ""]


def test_tuples_not_flattened():
    assert list(flatten([(1, 2), [(3, [4])]])) == [(1, 2), (3, [4])]


def test_dicts_and_sets_not_flattened():
    d = {"a": 1}
    s = frozenset([1])
    assert list(flatten([d, [s]])) == [d, s]


def test_none_and_falsy_values_kept():
    assert list(flatten([None, [0, False, ""], [None]])) == [None, 0, False, "", None]


def test_duplicates_kept():
    assert list(flatten([1, [1, [1]], 1])) == [1, 1, 1, 1]


def test_leading_and_trailing_nested():
    assert list(flatten([[1], 2, [3]])) == [1, 2, 3]


def test_deep_nesting_beyond_two_levels():
    assert list(flatten([1, [2, [3, [4, [5, [6]]]]]])) == [1, 2, 3, 4, 5, 6]


def test_wide_and_deep_mix():
    assert list(flatten([[1, 2], [[3], [4, [5, 6]]], [], 7])) == [1, 2, 3, 4, 5, 6, 7]


def test_list_subclass_flattened():
    class L(list):
        pass
    assert list(flatten([L([1, 2]), 3])) == [1, 2, 3]


def test_objects_identity_preserved():
    o = object()
    out = list(flatten([[o]]))
    assert len(out) == 1 and out[0] is o


def test_input_not_mutated():
    a = [1, [2, [3]]]
    list(flatten(a))
    assert a == [1, [2, [3]]]


def test_lazy_evaluation():
    g = flatten([1, [2, 3]])
    assert next(g) == 1
    assert next(g) == 2
    assert next(g) == 3
    with pytest.raises(StopIteration):
        next(g)


def test_non_iterable_input_raises():
    with pytest.raises(TypeError):
        list(flatten(5))


def test_non_iterable_input_raises_lazily():
    g = flatten(5)
    with pytest.raises(TypeError):
        next(g)


def test_large_flat():
    data = list(range(1000))
    assert list(flatten([data[:500], [data[500:]]])) == data


def test_moderate_depth():
    x = [1]
    for _ in range(100):
        x = [x]
    assert list(flatten(x)) == [1]
