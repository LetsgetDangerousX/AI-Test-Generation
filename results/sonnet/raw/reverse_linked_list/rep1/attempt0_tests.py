import pytest

from reverse_linked_list import reverse_linked_list
from node import Node


def build(values):
    """Build a linked list from values; return (head, list_of_nodes)."""
    nodes = [Node(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.successor = b
    head = nodes[0] if nodes else None
    return head, nodes


def to_list(head, limit=1000):
    out = []
    while head is not None:
        out.append(head.value)
        head = head.successor
        assert len(out) <= limit, "cycle detected"
    return out


def test_empty_list_returns_none():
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
    assert result.successor is nodes[0]
    assert nodes[0].successor is None
    assert to_list(result) == [2, 1]


def test_three_nodes():
    head, _ = build([1, 2, 3])
    assert to_list(reverse_linked_list(head)) == [3, 2, 1]


@pytest.mark.parametrize("values", [
    [1, 2, 3, 4],
    [1, 2, 3, 4, 5],
    list(range(10)),
    ["a", "b", "c"],
    [5, 5, 5],
    [1, 2, 1, 2],
    [0, None, 0],
    [-1, 0, 1],
])
def test_reversal_values(values):
    head, _ = build(values)
    result = reverse_linked_list(head)
    assert to_list(result) == list(reversed(values))


def test_new_head_is_old_tail_and_old_head_is_new_tail():
    head, nodes = build([1, 2, 3, 4])
    result = reverse_linked_list(head)
    assert result is nodes[-1]
    assert nodes[0].successor is None


def test_pointers_reversed_exactly():
    head, nodes = build([1, 2, 3, 4])
    reverse_linked_list(head)
    assert nodes[3].successor is nodes[2]
    assert nodes[2].successor is nodes[1]
    assert nodes[1].successor is nodes[0]
    assert nodes[0].successor is None


def test_node_identity_preserved_in_order():
    head, nodes = build(list(range(6)))
    result = reverse_linked_list(head)
    seen = []
    cur = result
    while cur is not None:
        seen.append(cur)
        cur = cur.successor
    assert len(seen) == 6
    assert all(a is b for a, b in zip(seen, reversed(nodes)))


def test_double_reverse_restores_original():
    head, nodes = build([1, 2, 3, 4, 5])
    once = reverse_linked_list(head)
    twice = reverse_linked_list(once)
    assert twice is nodes[0]
    assert to_list(twice) == [1, 2, 3, 4, 5]


def test_long_list():
    n = 500
    head, _ = build(list(range(n)))
    result = reverse_linked_list(head)
    assert to_list(result) == list(range(n - 1, -1, -1))


def test_values_unchanged():
    head, nodes = build([10, 20, 30])
    reverse_linked_list(head)
    assert [n.value for n in nodes] == [10, 20, 30]


def test_sublist_reversal_from_middle_node():
    head, nodes = build([1, 2, 3, 4])
    result = reverse_linked_list(nodes[1])
    assert result is nodes[3]
    assert to_list(result) == [4, 3, 2]
    # original head now points to the former second node, which is now the tail
    assert nodes[0].successor is nodes[1]
    assert nodes[1].successor is None
