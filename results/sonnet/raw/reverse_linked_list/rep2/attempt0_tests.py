import pytest

from node import Node
from reverse_linked_list import reverse_linked_list


def build(values):
    """Build a linked list and return (head, nodes)."""
    nodes = [Node(value=v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    head = nodes[0] if nodes else None
    return head, nodes


def to_list(head, limit=1000):
    out = []
    count = 0
    while head is not None:
        out.append(head.value)
        head = head.successor
        count += 1
        assert count < limit, "cycle detected"
    return out


def test_none_returns_none():
    assert reverse_linked_list(None) is None


def test_single_node_returns_same_node():
    head, nodes = build([1])
    result = reverse_linked_list(head)
    assert result is nodes[0]
    assert result.successor is None
    assert result.value == 1


def test_two_nodes():
    head, nodes = build([1, 2])
    result = reverse_linked_list(head)
    assert result is nodes[1]
    assert to_list(result) == [2, 1]
    assert nodes[0].successor is None


def test_three_nodes():
    head, nodes = build([1, 2, 3])
    result = reverse_linked_list(head)
    assert result is nodes[2]
    assert to_list(result) == [3, 2, 1]


@pytest.mark.parametrize("n", [4, 5, 10, 50, 200])
def test_various_lengths(n):
    values = list(range(n))
    head, nodes = build(values)
    result = reverse_linked_list(head)
    assert to_list(result) == values[::-1]
    assert result is nodes[-1]


def test_original_head_becomes_tail():
    head, nodes = build([1, 2, 3, 4])
    result = reverse_linked_list(head)
    assert nodes[0].successor is None
    assert to_list(result) == [4, 3, 2, 1]


def test_pointers_mutated_in_place_node_identity():
    head, nodes = build(["a", "b", "c", "d"])
    result = reverse_linked_list(head)
    assert result is nodes[3]
    assert nodes[3].successor is nodes[2]
    assert nodes[2].successor is nodes[1]
    assert nodes[1].successor is nodes[0]
    assert nodes[0].successor is None


def test_values_unchanged():
    head, nodes = build([5, 6, 7])
    reverse_linked_list(head)
    assert [n.value for n in nodes] == [5, 6, 7]


def test_double_reverse_restores_order():
    head, nodes = build([1, 2, 3, 4, 5])
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert twice is nodes[0]
    assert to_list(twice) == [1, 2, 3, 4, 5]


def test_duplicate_values():
    head, nodes = build([1, 1, 2, 2, 1])
    result = reverse_linked_list(head)
    assert to_list(result) == [1, 2, 2, 1, 1]
    assert result is nodes[4]
    assert result.successor is nodes[3]


def test_falsy_values_do_not_stop_traversal():
    head, nodes = build([0, "", None, False, 3])
    result = reverse_linked_list(head)
    assert result is nodes[4]
    assert to_list(result) == [3, False, None, "", 0]


def test_none_values_in_nodes_kept():
    head, nodes = build([None, None])
    result = reverse_linked_list(head)
    assert result is nodes[1]
    assert result.successor is nodes[0]
    assert nodes[0].successor is None


def test_reverse_from_middle_node():
    head, nodes = build([1, 2, 3, 4])
    result = reverse_linked_list(nodes[1])
    assert result is nodes[3]
    assert to_list(result) == [4, 3, 2]
    assert nodes[1].successor is None
    # the earlier node still points to the old second node
    assert nodes[0].successor is nodes[1]


def test_large_list():
    n = 900
    head, nodes = build(list(range(n)))
    result = reverse_linked_list(head)
    assert result is nodes[-1]
    assert to_list(result) == list(range(n - 1, -1, -1))
