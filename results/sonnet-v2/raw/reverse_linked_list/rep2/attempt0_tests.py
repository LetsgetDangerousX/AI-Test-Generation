import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


def build(values):
    """Build a linked list and return its nodes in original order."""
    nodes = [Node(value) for value in values]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    return nodes


def collect(head, limit):
    """Traverse from head, failing if more than `limit` nodes are reachable."""
    result = []
    while head is not None:
        assert len(result) < limit, "list is longer than expected or cyclic"
        result.append(head)
        head = head.successor
    return result


def test_empty_list_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returns_same_node():
    node = Node(1)
    assert reverse_linked_list(node) is node


def test_single_node_successor_stays_none():
    node = Node(1)
    reverse_linked_list(node)
    assert node.successor is None
    assert node.value == 1


def test_two_nodes_returns_old_tail():
    first, second = build([1, 2])
    assert reverse_linked_list(first) is second


def test_two_nodes_pointers_are_swapped():
    first, second = build([1, 2])
    reverse_linked_list(first)
    assert second.successor is first
    assert first.successor is None


def test_three_nodes_every_pointer_is_reversed():
    first, second, third = build(["a", "b", "c"])
    head = reverse_linked_list(first)
    assert head is third
    assert third.successor is second
    assert second.successor is first
    assert first.successor is None


@pytest.mark.parametrize(
    "values, expected",
    [
        ([1], [1]),
        ([1, 2], [2, 1]),
        ([1, 2, 3], [3, 2, 1]),
        ([1, 2, 3, 4], [4, 3, 2, 1]),
        ([5, 1, 4, 2, 3], [3, 2, 4, 1, 5]),
        ([7, 7, 7], [7, 7, 7]),
        ([1, 2, 2, 3], [3, 2, 2, 1]),
        ([0, 0, 1], [1, 0, 0]),
        ([None, False, "", 0], [0, "", False, None]),
        (["x", 2, 3.5, (4,)], [(4,), 3.5, 2, "x"]),
    ],
)
def test_values_come_out_in_reverse_order(values, expected):
    nodes = build(values)
    head = reverse_linked_list(nodes[0])
    result = [node.value for node in collect(head, len(values))]
    assert result == expected
    assert [type(v) for v in result] == [type(v) for v in expected]


@pytest.mark.parametrize("size", [1, 2, 3, 10, 101])
def test_original_node_objects_are_reused(size):
    nodes = build(range(size))
    head = reverse_linked_list(nodes[0])
    result = collect(head, size)
    assert len(result) == size
    assert all(actual is expected for actual, expected in zip(result, reversed(nodes)))


@pytest.mark.parametrize("size", [1, 2, 5])
def test_node_values_are_not_moved_between_nodes(size):
    nodes = build(range(size))
    reverse_linked_list(nodes[0])
    assert [node.value for node in nodes] == list(range(size))


def test_mutable_values_keep_identity():
    payloads = [[1], {"two": 2}, {3}]
    nodes = build(payloads)
    reverse_linked_list(nodes[0])
    assert all(node.value is payload for node, payload in zip(nodes, payloads))


def test_reversing_twice_restores_original_list():
    nodes = build([1, 2, 3, 4, 5])
    reversed_head = reverse_linked_list(nodes[0])
    restored_head = reverse_linked_list(reversed_head)
    assert restored_head is nodes[0]
    result = collect(restored_head, len(nodes))
    assert len(result) == len(nodes)
    assert all(actual is expected for actual, expected in zip(result, nodes))


def test_reversing_from_middle_only_reverses_the_suffix():
    first, second, third, fourth = build([1, 2, 3, 4])
    head = reverse_linked_list(third)
    assert head is fourth
    assert fourth.successor is third
    assert third.successor is None
    assert first.successor is second
    assert second.successor is third


def test_other_node_attributes_are_untouched():
    successors, predecessors, incoming, outgoing = [], [], [], []
    tail = Node(2)
    head = Node(1, tail, successors, predecessors, incoming, outgoing)
    reverse_linked_list(head)
    assert head.successors is successors
    assert head.predecessors is predecessors
    assert head.incoming_nodes is incoming
    assert head.outgoing_nodes is outgoing
    assert successors == []
    assert predecessors == []
    assert incoming == []
    assert outgoing == []


def test_long_list_is_reversed_without_recursion_limit():
    size = 20000
    nodes = build(range(size))
    head = reverse_linked_list(nodes[0])
    assert head is nodes[-1]
    assert [node.value for node in collect(head, size)] == list(range(size - 1, -1, -1))


def test_object_without_successor_raises_attribute_error():
    with pytest.raises(AttributeError):
        reverse_linked_list(object())


def test_missing_argument_raises_type_error():
    with pytest.raises(TypeError):
        reverse_linked_list()
