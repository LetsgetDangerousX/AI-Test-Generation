import pytest

from node import Node
from reverse_linked_list import reverse_linked_list

MAX_STEPS = 100_000


def build(values):
    """Build a singly-linked list from values; return the head (or None)."""
    head = None
    for value in reversed(values):
        head = Node(value, successor=head)
    return head


def nodes_of(head):
    """Walk the list from head and return the node objects in order.

    Bounded so that a buggy (cyclic) result fails instead of hanging.
    """
    result = []
    current = head
    while current is not None:
        result.append(current)
        if len(result) > MAX_STEPS:
            raise AssertionError("list is cyclic or unexpectedly long")
        current = current.successor
    return result


def values_of(head):
    return [n.value for n in nodes_of(head)]


# ---------- empty and single-node cases ----------

def test_empty_list_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returns_same_node():
    node = Node("only")
    result = reverse_linked_list(node)
    assert result is node
    assert result.successor is None
    assert result.value == "only"


def test_single_node_successor_stays_none():
    node = Node(1)
    reverse_linked_list(node)
    assert node.successor is None


# ---------- small lists, exact values ----------

def test_two_nodes_are_swapped():
    a = Node("a")
    b = Node("b", successor=a)
    head = b  # list: b -> a
    result = reverse_linked_list(head)
    assert result is a
    assert values_of(result) == ["a", "b"]


@pytest.mark.parametrize(
    "values, expected",
    [
        ([1, 2], [2, 1]),
        ([1, 2, 3], [3, 2, 1]),
        ([1, 2, 3, 4], [4, 3, 2, 1]),
        ([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]),
        (["a", "b", "c"], ["c", "b", "a"]),
        ([0, 0, 0], [0, 0, 0]),
        ([-1, 0, 1], [1, 0, -1]),
        ([None, 1], [1, None]),
        ([1, None, 2], [2, None, 1]),
        ([0, "", False, None], [None, False, "", 0]),
        ([1.5, 2.5], [2.5, 1.5]),
    ],
)
def test_reverses_values_exactly(values, expected):
    head = build(values)
    result = reverse_linked_list(head)
    assert values_of(result) == expected


# ---------- pointer structure and identity ----------

def test_returned_head_is_original_tail():
    originals = [Node(i) for i in range(5)]
    for left, right in zip(originals, originals[1:]):
        left.successor = right
    result = reverse_linked_list(originals[0])
    assert result is originals[-1]


def test_original_head_becomes_tail():
    originals = [Node(i) for i in range(4)]
    for left, right in zip(originals, originals[1:]):
        left.successor = right
    head = originals[0]
    reverse_linked_list(head)
    assert head.successor is None


@pytest.mark.parametrize("length", [2, 3, 5, 10])
def test_nodes_are_reused_not_copied(length):
    originals = [Node(i) for i in range(length)]
    for left, right in zip(originals, originals[1:]):
        left.successor = right
    result = reverse_linked_list(originals[0])
    reversed_nodes = nodes_of(result)
    assert len(reversed_nodes) == length
    for new_node in reversed_nodes:
        assert any(new_node is old for old in originals)
    assert [id(n) for n in reversed_nodes] == [id(n) for n in reversed(originals)]


@pytest.mark.parametrize("length", [2, 3, 6])
def test_each_successor_points_to_former_predecessor(length):
    originals = [Node(i) for i in range(length)]
    for left, right in zip(originals, originals[1:]):
        left.successor = right
    result = reverse_linked_list(originals[0])
    current = result
    for expected_next in reversed(originals[:-1]):
        assert current.successor is expected_next
        current = current.successor
    assert current.successor is None


def test_no_nodes_lost_or_added():
    head = build(list(range(7)))
    before = nodes_of(head)
    result = reverse_linked_list(head)
    after = nodes_of(result)
    assert len(after) == len(before) == 7
    assert set(map(id, after)) == set(map(id, before))


def test_values_are_not_modified():
    head = build(["x", "y", "z"])
    original_nodes = nodes_of(head)
    original_values = [n.value for n in original_nodes]
    reverse_linked_list(head)
    assert [n.value for n in original_nodes] == original_values


def test_other_attributes_are_not_modified():
    marker_in = object()
    marker_out = object()
    nodes = [
        Node(i, incoming_nodes=[marker_in], outgoing_nodes=[marker_out])
        for i in range(3)
    ]
    for left, right in zip(nodes, nodes[1:]):
        left.successor = right
    reverse_linked_list(nodes[0])
    for n in nodes:
        assert n.incoming_nodes == [marker_in]
        assert n.outgoing_nodes == [marker_out]


# ---------- properties ----------

def test_reversing_twice_restores_original_order():
    values = [3, 1, 4, 1, 5, 9, 2, 6]
    head = build(values)
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert values_of(twice) == values


def test_reversing_twice_restores_original_head_identity():
    head = build([10, 20, 30])
    original_head = head
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert twice is original_head


def test_palindrome_values_unchanged():
    values = [1, 2, 3, 2, 1]
    result = reverse_linked_list(build(values))
    assert values_of(result) == values


def test_long_list_reversed_correctly():
    n = 10_000
    values = list(range(n))
    result = reverse_linked_list(build(values))
    assert values_of(result) == list(reversed(values))


# ---------- error conditions ----------

@pytest.mark.parametrize("bad_input", [5, "abc", object()])
def test_non_node_input_raises_attribute_error(bad_input):
    with pytest.raises(AttributeError):
        reverse_linked_list(bad_input)
