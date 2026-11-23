import types
import pytest
from flatten import flatten


def test_example():
    assert list(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]


def test_returns_generator():
    assert isinstance(flatten([1]), types.GeneratorType)


def test_empty_list():
    assert list(flatten([])) == []


def test_flat_list():
    assert list(flatten([1, 2, 3])) == [1, 2, 3]


def test_only_empty_nested():
    assert list(flatten([[], [[]], [[], []]])) == []


def test_single_deep_nesting():
    assert list(flatten([[[[[[7]]]]]])) == [7]


def test_deep_nesting_with_siblings():
    assert list(flatten([1, [2, [3, [4, [5]]]], 6])) == [1, 2, 3, 4, 5, 6]


def test_order_preserved():
    assert list(flatten([[3, 1], [2], 0, [[5], 4]])) == [3, 1, 2, 0, 5, 4]


def test_trailing_and_leading_elements():
    assert list(flatten([0, [1], 2])) == [0, 1, 2]
    assert list(flatten([[1], 2])) == [1, 2]
    assert list(flatten([1, [2]])) == [1, 2]


def test_strings_not_split():
    assert list(flatten(["abc", ["de", "f"]])) == ["abc", "de", "f"]


def test_empty_string_kept():
    assert list(flatten(["", [""]])) == ["", ""]


def test_tuples_not_flattened():
    assert list(flatten([(1, 2), [(3, [4])]])) == [(1, 2), (3, [4])]


def test_dicts_and_sets_not_flattened():
    d = {"a": 1}
    s = {1, 2}
    assert list(flatten([d, [s]])) == [d, s]


def test_none_and_falsy_values_kept():
    assert list(flatten([None, [0, [False, ""]], None])) == [None, 0, False, "", None]


def test_duplicates_kept():
    assert list(flatten([1, [1, [1]], 1])) == [1, 1, 1, 1]


def test_mixed_types():
    assert list(flatten([1, "a", [2.5, [None, True]]])) == [1, "a", 2.5, None, True]


def test_list_subclass_flattened():
    class L(list):
        pass

    assert list(flatten([L([1, L([2])]), 3])) == [1, 2, 3]


def test_same_sublist_referenced_twice():
    sub = [1, 2]
    assert list(flatten([sub, sub])) == [1, 2, 1, 2]


def test_input_not_mutated():
    data = [[1, [2]], 3]
    list(flatten(data))
    assert data == [[1, [2]], 3]


def test_lazy_evaluation():
    gen = flatten([1, 2, 3])
    assert next(gen) == 1
    assert next(gen) == 2
    assert next(gen) == 3
    with pytest.raises(StopIteration):
        next(gen)


def test_deep_recursion_moderate():
    data = 1
    for _ in range(200):
        data = [data]
    assert list(flatten(data)) == [1]


def test_non_iterable_input_raises():
    with pytest.raises(TypeError):
        list(flatten(5))


def test_wide_list():
    assert list(flatten([[i] for i in range(1000)])) == list(range(1000))
