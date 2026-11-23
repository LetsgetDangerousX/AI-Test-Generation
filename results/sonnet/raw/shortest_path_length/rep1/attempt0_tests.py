import pytest

from shortest_path_length import shortest_path_length, get, insert_or_update
from node import Node


def build(edges, names):
    """Build nodes by name and a length_by_edge dict keyed by Node pairs."""
    nodes = {n: Node(value=n, successors=[], predecessors=[],
                     incoming_nodes=[], outgoing_nodes=[]) for n in names}
    lengths = {}
    for (a, b), w in edges.items():
        nodes[a].successors.append(nodes[b])
        lengths[nodes[a], nodes[b]] = w
    return nodes, lengths


def test_start_equals_goal_is_zero():
    nodes, lengths = build({("A", "B"): 3}, "AB")
    assert shortest_path_length(lengths, nodes["A"], nodes["A"]) == 0


def test_single_edge():
    nodes, lengths = build({("A", "B"): 3}, "AB")
    assert shortest_path_length(lengths, nodes["A"], nodes["B"]) == 3


def test_chain():
    nodes, lengths = build({("A", "B"): 3, ("B", "C"): 4}, "ABC")
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 7
    assert shortest_path_length(lengths, nodes["A"], nodes["B"]) == 3


def test_indirect_path_shorter_than_direct():
    nodes, lengths = build({("A", "B"): 1, ("B", "C"): 1, ("A", "C"): 5}, "ABC")
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 2


def test_direct_path_shorter_than_indirect():
    nodes, lengths = build({("A", "C"): 2, ("A", "B"): 1, ("B", "C"): 5}, "ABC")
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 2


def test_diamond_with_update():
    nodes, lengths = build(
        {("A", "B"): 1, ("A", "C"): 4, ("B", "C"): 2, ("B", "D"): 6, ("C", "D"): 3},
        "ABCD")
    assert shortest_path_length(lengths, nodes["A"], nodes["D"]) == 6
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 3


def test_unreachable_goal_is_inf():
    nodes, lengths = build({("A", "B"): 1}, "ABC")
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == float("inf")


def test_edges_are_directed():
    nodes, lengths = build({("A", "B"): 1}, "AB")
    assert shortest_path_length(lengths, nodes["B"], nodes["A"]) == float("inf")


def test_start_without_successors():
    nodes, lengths = build({}, "AB")
    assert shortest_path_length(lengths, nodes["A"], nodes["B"]) == float("inf")


def test_cycle_terminates():
    nodes, lengths = build({("A", "B"): 1, ("B", "A"): 1, ("B", "C"): 2}, "ABC")
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 3


def test_goal_not_in_graph():
    nodes, lengths = build({("A", "B"): 1}, "ABX")
    assert shortest_path_length(lengths, nodes["A"], nodes["X"]) == float("inf")


def test_float_lengths():
    nodes, lengths = build({("A", "B"): 0.5, ("B", "C"): 0.25}, "ABC")
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 0.75


def test_missing_edge_length_raises():
    nodes, _ = build({("A", "B"): 1}, "AB")
    with pytest.raises(KeyError):
        shortest_path_length({}, nodes["A"], nodes["B"])


def test_longer_path_chosen_when_cheaper():
    nodes, lengths = build(
        {("A", "B"): 1, ("B", "C"): 2, ("C", "D"): 3, ("A", "D"): 10}, "ABCD")
    assert shortest_path_length(lengths, nodes["A"], nodes["D"]) == 6


# ---- get ----

def test_get_found():
    heap = [(1, "a"), (2, "b")]
    assert get(heap, "a") == 1
    assert get(heap, "b") == 2


def test_get_missing_returns_zero():
    assert get([(1, "a")], "z") == 0


def test_get_empty():
    assert get([], "a") == 0


# ---- insert_or_update ----

def test_insert_new_node():
    heap = []
    assert insert_or_update(heap, (5, "a")) is None
    assert heap == [(5, "a")]


def test_insert_new_keeps_heap_min_first():
    heap = [(2, "b")]
    insert_or_update(heap, (1, "a"))
    assert heap[0] == (1, "a")
    assert sorted(heap) == [(1, "a"), (2, "b")]


def test_update_existing_replaces():
    heap = [(1, "a"), (5, "b")]
    assert insert_or_update(heap, (3, "b")) is None
    assert len(heap) == 2
    assert get(heap, "b") == 3
    assert get(heap, "a") == 1


def test_update_does_not_duplicate():
    heap = [(4, "a")]
    insert_or_update(heap, (2, "a"))
    assert heap == [(2, "a")]
