import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


def build(values):
    """Build a linked list and return its nodes in original order."""
    nodes = [Node(value) for value in values]
    for current, following in zip(nodes, nodes[1:]):
        current.successor = following
    return nodes


def walk(head, limit):
    """Collect nodes from head, failing if more than `limit` are reachable."""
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


def test_three_nodes_pointers():
    a, b, c = build(["a", "b", "c"])
    head = reverse_linked_list(a)
    assert head is c
    assert c.successor is b
    assert b.successor is a
    assert a.successor is None


@pytest.mark.parametrize(
    "values",
    [
        [1],
        [1, 2],
        [1, 2, 3],
        [1, 2, 3, 4],
        [5, 4, 3, 2, 1],
        [7, 7, 7],
        [1, 2, 2, 1],
        [0, 1, 2],
        [1, 0, 2],
        [1, 2, 0],
        [None, None],
        [False, "", [], 0],
        ["x", 3.5, (1, 2), {"k": "v"}],
    ],
)
def test_values_are_reversed(values):
    nodes = build(values)
    head = reverse_linked_list(nodes[0])
    result = walk(head, len(values))
    assert [n.value for n in result] == values[::-1]


@pytest.mark.parametrize("size", [1, 2, 3, 10, 101])
def test_same_node_objects_are_relinked(size):
    nodes = build(range(size))
    head = reverse_linked_list(nodes[0])
    result = walk(head, size)
    assert len(result) == size
    assert all(actual is expected for actual, expected in zip(result, nodes[::-1]))


@pytest.mark.parametrize("size", [2, 3, 10])
def test_node_values_are_not_mutated(size):
    nodes = build(range(size))
    reverse_linked_list(nodes[0])
    assert [n.value for n in nodes] == list(range(size))


@pytest.mark.parametrize("size", [1, 2, 5, 20])
def test_reversing_twice_restores_original(size):
    nodes = build(range(size))
    head = reverse_linked_list(reverse_linked_list(nodes[0]))
    assert head is nodes[0]
    result = walk(head, size)
    assert len(result) == size
    assert all(actual is expected for actual, expected in zip(result, nodes))


def test_long_list_does_not_hit_recursion_limit():
    size = 20000
    nodes = build(range(size))
    head = reverse_linked_list(nodes[0])
    assert head is nodes[-1]
    assert [n.value for n in walk(head, size)] == list(range(size - 1, -1, -1))


def test_starting_mid_list_reverses_only_the_suffix():
    a, b, c, d = build([1, 2, 3, 4])
    head = reverse_linked_list(b)
    assert head is d
    assert d.successor is c
    assert c.successor is b
    assert b.successor is None
    assert a.successor is b


def test_other_node_attributes_are_untouched():
    successors = [object()]
    predecessors = [object()]
    incoming = [object()]
    outgoing = [object()]
    tail = Node(2)
    head = Node(1, tail, successors, predecessors, incoming, outgoing)
    reverse_linked_list(head)
    assert head.successors is successors
    assert head.predecessors is predecessors
    assert head.incoming_nodes is incoming
    assert head.outgoing_nodes is outgoing
    assert len(successors) == 1
    assert len(predecessors) == 1
    assert len(incoming) == 1
    assert len(outgoing) == 1
