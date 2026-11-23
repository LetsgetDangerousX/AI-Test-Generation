import pytest

from shortest_path_length import shortest_path_length, get, insert_or_update
from node import Node


def build(edges, names):
    """Build nodes and a length_by_edge dict from (src, dst, length) triples."""
    nodes = {n: Node(value=n, successors=[]) for n in names}
    lengths = {}
    for s, d, w in edges:
        nodes[s].successors.append(nodes[d])
        lengths[(nodes[s], nodes[d])] = w
    return nodes, lengths


def run(edges, names, start, goal):
    nodes, lengths = build(edges, names)
    return shortest_path_length(lengths, nodes[start], nodes[goal])


def test_start_equals_goal():
    assert run([("A", "B", 3)], "AB", "A", "A") == 0


def test_start_equals_goal_no_edges():
    assert run([], "A", "A", "A") == 0


def test_single_edge():
    assert run([("A", "B", 5)], "AB", "A", "B") == 5


def test_chain():
    assert run([("A", "B", 1), ("B", "C", 2)], "ABC", "A", "C") == 3


def test_unreachable_goal():
    assert run([("A", "B", 1)], "ABC", "A", "C") == float("inf")


def test_directed_edge_not_traversed_backwards():
    assert run([("B", "A", 1)], "AB", "A", "B") == float("inf")


def test_shorter_indirect_path_beats_direct_edge():
    edges = [("A", "B", 1), ("B", "C", 1), ("A", "C", 5)]
    assert run(edges, "ABC", "A", "C") == 2


def test_diamond():
    edges = [("A", "B", 1), ("A", "C", 4), ("B", "D", 5), ("C", "D", 1)]
    assert run(edges, "ABCD", "A", "D") == 5


def test_longer_hop_path_with_lower_total():
    edges = [("A", "D", 10), ("A", "B", 1), ("B", "C", 2), ("C", "D", 3)]
    assert run(edges, "ABCD", "A", "D") == 6


def test_existing_smaller_distance_is_kept():
    edges = [("A", "B", 1), ("A", "C", 2), ("B", "C", 5)]
    assert run(edges, "ABC", "A", "C") == 2


def test_cycle_handled():
    edges = [("A", "B", 1), ("B", "A", 1), ("B", "C", 2)]
    assert run(edges, "ABC", "A", "C") == 3


def test_float_lengths():
    edges = [("A", "B", 0.5), ("B", "C", 0.25)]
    assert run(edges, "ABC", "A", "C") == 0.75


def test_goal_intermediate_not_beyond():
    edges = [("A", "B", 2), ("B", "C", 3)]
    assert run(edges, "ABC", "A", "B") == 2


def test_update_through_later_node():
    edges = [("A", "B", 1), ("A", "C", 7), ("B", "D", 2),
             ("D", "C", 1), ("C", "E", 10)]
    assert run(edges, "ABCDE", "A", "E") == 14


def test_get_present():
    heap = [(1, "a"), (3, "b")]
    assert get(heap, "b") == 3
    assert get(heap, "a") == 1


def test_get_missing_returns_zero():
    assert get([(1, "a")], "z") == 0


def test_get_empty():
    assert get([], "a") == 0


def test_insert_or_update_updates_existing():
    heap = [(1, "a"), (3, "b")]
    assert insert_or_update(heap, (2, "b")) is None
    assert heap == [(1, "a"), (2, "b")]


def test_insert_or_update_inserts_new():
    heap = [(1, "a"), (3, "b")]
    assert insert_or_update(heap, (0, "c")) is None
    assert len(heap) == 3
    assert heap[0] == (0, "c")
    assert sorted(heap) == [(0, "c"), (1, "a"), (3, "b")]


def test_insert_into_empty():
    heap = []
    insert_or_update(heap, (4, "x"))
    assert heap == [(4, "x")]


def test_missing_edge_length_raises_keyerror():
    a = Node(value="A", successors=[])
    b = Node(value="B", successors=[])
    a.successors.append(b)
    with pytest.raises(KeyError):
        shortest_path_length({}, a, b)
