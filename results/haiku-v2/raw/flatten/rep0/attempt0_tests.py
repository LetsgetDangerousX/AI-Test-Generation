import types

import pytest

from flatten import flatten


# --- Normal cases -----------------------------------------------------------

@pytest.mark.parametrize(
    "nested, expected",
    [
        ([], []),
        ([[]], []),
        ([[], [[]], [[], []]], []),
        ([1], [1]),
        ([[1]], [1]),
        ([1, [2, 3], 4], [1, 2, 3, 4]),
        ([[1, [], [2, 3]], [[4]], 5], [1, 2, 3, 4, 5]),
        ([[[[[]]]]], []),
        ([[[[[1]]]], 2], [1, 2]),
        ([1, 2, 3], [1, 2, 3]),
        ([[1, 2], [3, 4], [5, 6]], [1, 2, 3, 4, 5, 6]),
        ([[], 1, [], 2, []], [1, 2]),
    ],
)
def test_flatten_values(nested, expected):
    assert list(flatten(nested)) == expected


def test_example_from_spec():
    assert list(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]


def test_preserves_left_to_right_order():
    data = [[9, [8, [7]]], 6, [[5, 4], 3], 2, [1]]
    assert list(flatten(data)) == [9, 8, 7, 6, 5, 4, 3, 2, 1]


def test_only_one_level_of_structure_removed_per_list_element_is_fully_flattened():
    # Every list at every depth is flattened, not just the first level.
    assert list(flatten([[[[1]], [[2]]], [[[3]]]])) == [1, 2, 3]


# --- Falsy and special non-list values are preserved -----------------------

def test_falsy_values_are_kept_with_their_types():
    out = list(flatten([[0, False, None, "", 0.0], []]))
    assert out == [0, False, None, "", 0.0]
    assert [type(x) for x in out] == [int, bool, type(None), str, float]


def test_falsy_values_not_dropped_when_nested_deeply():
    out = list(flatten([[[None]], [[False]], [[0]], [[""]]]))
    assert [type(x) for x in out] == [type(None), bool, int, str]
    assert out[0] is None
    assert out[1] is False
    assert out[2] == 0 and type(out[2]) is int
    assert out[3] == ""


def test_strings_are_not_split():
    assert list(flatten(["ab", ["cd"]])) == ["ab", "cd"]


def test_bytes_are_not_split():
    assert list(flatten([[b"xy"], b"z"])) == [b"xy", b"z"]


def test_dict_is_kept_as_single_item():
    d = {"a": 1, "b": [2]}
    out = list(flatten([[d], 3]))
    assert len(out) == 2
    assert out[0] is d
    assert out[1] == 3


def test_set_is_kept_as_single_item():
    s = {1, 2}
    out = list(flatten([[s]]))
    assert len(out) == 1
    assert out[0] is s


def test_tuple_is_not_flattened():
    t = (1, [2])
    out = list(flatten([t, [3]]))
    assert len(out) == 2
    assert out[0] is t
    assert out[1] == 3


def test_none_items_are_kept():
    assert list(flatten([None, [None], [[None]]])) == [None, None, None]


def test_identity_of_non_list_objects_is_preserved():
    a = object()
    b = object()
    out = list(flatten([[a], [[b]]]))
    assert len(out) == 2
    assert out[0] is a
    assert out[1] is b


def test_list_subclass_is_flattened():
    class MyList(list):
        pass

    assert list(flatten([MyList([1, MyList([2])]), 3])) == [1, 2, 3]


# --- Shared references and input immutability -------------------------------

def test_shared_sublist_is_emitted_each_time_it_appears():
    sub = [1, 2]
    assert list(flatten([sub, sub])) == [1, 2, 1, 2]


def test_input_is_not_mutated():
    data = [[1, [2, 3]], [], [[4]], 5]
    snapshot = [[1, [2, 3]], [], [[4]], 5]
    list(flatten(data))
    assert data == snapshot
    assert len(data) == 4
    assert data[0] == [1, [2, 3]]
    assert data[1] == []


def test_calling_twice_gives_same_result_on_same_input():
    data = [[1, [2]], [3]]
    assert list(flatten(data)) == [1, 2, 3]
    assert list(flatten(data)) == [1, 2, 3]


# --- Generator behavior -----------------------------------------------------

def test_returns_a_generator_not_a_list():
    result = flatten([[1], 2])
    assert isinstance(result, types.GeneratorType)
    assert not isinstance(result, list)


def test_generator_is_exhausted_after_full_consumption():
    g = flatten([1, [2]])
    assert list(g) == [1, 2]
    assert list(g) == []


def test_next_raises_stop_iteration_when_done():
    g = flatten([])
    with pytest.raises(StopIteration):
        next(g)


def test_independent_generators_do_not_share_state():
    g1 = flatten([[1, 2], 3])
    g2 = flatten([[10], [20, 30]])
    assert next(g1) == 1
    assert next(g2) == 10
    assert next(g1) == 2
    assert next(g2) == 20
    assert list(g1) == [3]
    assert list(g2) == [30]


def test_iter_of_generator_is_itself():
    g = flatten([1])
    assert iter(g) is g


class TrackedList(list):
    def __init__(self, *args):
        super().__init__(*args)
        self.iter_calls = 0

    def __iter__(self):
        self.iter_calls += 1
        return super().__iter__()


def test_sublists_are_consumed_lazily():
    inner = TrackedList([2, 3])
    g = flatten([1, inner, 4])
    assert next(g) == 1
    assert inner.iter_calls == 0
    assert list(g) == [2, 3, 4]
    assert inner.iter_calls == 1


# --- Boundary and scale -----------------------------------------------------

def test_empty_input_yields_nothing():
    assert list(flatten([])) == []


def test_single_non_list_element():
    assert list(flatten([42])) == [42]


def test_many_empty_nested_lists_yield_nothing():
    assert list(flatten([[] for _ in range(1000)])) == []


def test_deep_nesting_single_value():
    x = [7]
    for _ in range(200):
        x = [x]
    assert list(flatten(x)) == [7]


def test_deep_nesting_with_values_at_each_level():
    depth = 100
    x = []
    for i in range(depth):
        x = [i, x]
    # Values are 0..depth-1 from outermost to innermost, in order.
    assert list(flatten(x)) == list(range(depth - 1, -1, -1))


def test_wide_flat_input_is_preserved():
    data = [[i] for i in range(10000)]
    assert list(flatten(data)) == list(range(10000))


def test_large_flat_list_of_lists_count():
    data = [[i, i + 1] for i in range(0, 2000, 2)]
    out = list(flatten(data))
    assert len(out) == 2000
    assert out[0] == 0 and out[-1] == 1999


# --- Error conditions -------------------------------------------------------

@pytest.mark.parametrize("bad", [5, None, 3.14, object()])
def test_non_iterable_input_raises_type_error_on_iteration(bad):
    with pytest.raises(TypeError):
        list(flatten(bad))


def test_error_is_raised_on_first_next_not_on_call():
    # Creating the generator itself does not validate the input.
    g = flatten(5)
    assert isinstance(g, types.GeneratorType)
    with pytest.raises(TypeError):
        next(g)
