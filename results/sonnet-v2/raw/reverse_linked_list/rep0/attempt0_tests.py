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
    """Collect nodes from head, failing if there are more than limit (cycle guard)."""
    result = []
    while head is not None:
        assert len(result) < limit, "list is longer than expected or cyclic"
        result.append(head)
        head = head.successor
    return result


def assert_same_nodes(actual, expected):
    assert len(actual) == len(expected)
    for got, want in zip(actual, expected):
        assert got is want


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


def test_three_nodes_each_pointer():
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
        [3, 1, 4, 1, 5, 9, 2, 6],
        [7, 7, 7],
        [0, 0],
        [None, None, None],
        [0, False, "", None, []],
        [-1, 2.5, "x", (1, 2)],
    ],
)
def test_values_are_reversed(values):
    nodes = build(values)
    head = reverse_linked_list(nodes[0])
    result = walk(head, len(values))
    assert [n.value for n in result] == values[::-1]


@pytest.mark.parametrize("size", [1, 2, 3, 4, 5, 10, 101])
def test_original_node_objects_are_reused_in_reverse_order(size):
    nodes = build(range(size))
    head = reverse_linked_list(nodes[0])
    assert_same_nodes(walk(head, size), nodes[::-1])


@pytest.mark.parametrize("size", [1, 2, 5])
def test_original_head_becomes_tail(size):
    nodes = build(range(size))
    reverse_linked_list(nodes[0])
    assert nodes[0].successor is None


def test_values_stay_with_their_nodes():
    nodes = build(["a", "b", "c", "d"])
    reverse_linked_list(nodes[0])
    assert [n.value for n in nodes] == ["a", "b", "c", "d"]


def test_other_attributes_are_not_replaced():
    nodes = build([1, 2, 3])
    markers = []
    for node in nodes:
        marker = ([], [], [], [])
        (
            node.successors,
            node.predecessors,
            node.incoming_nodes,
            node.outgoing_nodes,
        ) = marker
        markers.append(marker)
    reverse_linked_list(nodes[0])
    for node, marker in zip(nodes, markers):
        assert node.successors is marker[0]
        assert node.predecessors is marker[1]
        assert node.incoming_nodes is marker[2]
        assert node.outgoing_nodes is marker[3]
        assert marker == ([], [], [], [])


@pytest.mark.parametrize("size", [1, 2, 3, 8])
def test_reversing_twice_restores_original_list(size):
    nodes = build(range(size))
    head = reverse_linked_list(reverse_linked_list(nodes[0]))
    assert head is nodes[0]
    assert_same_nodes(walk(head, size), nodes)


def test_reversing_from_middle_only_reverses_suffix():
    a, b, c, d = build([1, 2, 3, 4])
    head = reverse_linked_list(b)
    assert head is d
    assert_same_nodes(walk(head, 3), [d, c, b])
    assert a.successor is b
    assert b.successor is None


def test_long_list_does_not_hit_recursion_limit():
    size = 20000
    nodes = build(range(size))
    head = reverse_linked_list(nodes[0])
    assert head is nodes[-1]
    assert [n.value for n in walk(head, size)] == list(range(size - 1, -1, -1))


@pytest.mark.parametrize("bad_input", [1, "abc", object()])
def test_truthy_non_node_raises_attribute_error(bad_input):
    with pytest.raises(AttributeError):
        reverse_linked_list(bad_input)
