import pytest

from shortest_path_length import shortest_path_length, get, insert_or_update
from node import Node


def build(edges, names):
    """Build nodes and a length dict. edges: list of (from, to, length)."""
    nodes = {n: Node(value=n, successors=[], predecessors=[],
                     incoming_nodes=[], outgoing_nodes=[]) for n in names}
    lengths = {}
    for a, b, w in edges:
        nodes[a].successors.append(nodes[b])
        lengths[nodes[a], nodes[b]] = w
    return nodes, lengths


def test_start_equals_goal():
    n, l = build([("A", "B", 3)], "AB")
    assert shortest_path_length(l, n["A"], n["A"]) == 0


def test_single_edge():
    n, l = build([("A", "B", 5)], "AB")
    assert shortest_path_length(l, n["A"], n["B"]) == 5


def test_chain():
    n, l = build([("A", "B", 1), ("B", "C", 2), ("C", "D", 3)], "ABCD")
    assert shortest_path_length(l, n["A"], n["D"]) == 6
    assert shortest_path_length(l, n["A"], n["C"]) == 3
    assert shortest_path_length(l, n["B"], n["D"]) == 5


def test_shortcut_via_intermediate():
    n, l = build([("A", "B", 1), ("B", "C", 1), ("A", "C", 5)], "ABC")
    assert shortest_path_length(l, n["A"], n["C"]) == 2


def test_direct_edge_shorter_than_detour():
    n, l = build([("A", "B", 1), ("B", "C", 10), ("A", "C", 2)], "ABC")
    assert shortest_path_length(l, n["A"], n["C"]) == 2


def test_diamond_update_to_better():
    n, l = build([("A", "B", 1), ("A", "C", 2), ("B", "D", 5), ("C", "D", 1)], "ABCD")
    assert shortest_path_length(l, n["A"], n["D"]) == 3


def test_diamond_other_side():
    n, l = build([("A", "B", 1), ("A", "C", 4), ("B", "D", 1), ("C", "D", 1)], "ABCD")
    assert shortest_path_length(l, n["A"], n["D"]) == 2


def test_unreachable_is_inf():
    n, l = build([("A", "B", 1)], "ABC")
    assert shortest_path_length(l, n["A"], n["C"]) == float("inf")


def test_direction_respected():
    n, l = build([("A", "B", 1)], "AB")
    assert shortest_path_length(l, n["B"], n["A"]) == float("inf")


def test_cycle():
    n, l = build([("A", "B", 1), ("B", "A", 1), ("B", "C", 2)], "ABC")
    assert shortest_path_length(l, n["A"], n["C"]) == 3


def test_float_lengths():
    n, l = build([("A", "B", 0.5), ("B", "C", 0.25)], "ABC")
    assert shortest_path_length(l, n["A"], n["C"]) == 0.75


def test_longer_path_with_fewer_hops_loses():
    n, l = build([("A", "D", 10), ("A", "B", 1), ("B", "C", 1), ("C", "D", 1)], "ABCD")
    assert shortest_path_length(l, n["A"], n["D"]) == 3


def test_no_successors_start():
    n, l = build([], "AB")
    assert shortest_path_length(l, n["A"], n["B"]) == float("inf")


def test_goal_distance_not_affected_by_later_nodes():
    n, l = build([("A", "B", 2), ("A", "C", 7), ("C", "B", 1)], "ABC")
    assert shortest_path_length(l, n["A"], n["B"]) == 2
    assert shortest_path_length(l, n["A"], n["C"]) == 7


# get / insert_or_update

def test_get_empty():
    assert get([], "x") == 0


def test_get_found():
    assert get([(3, "a"), (5, "b")], "b") == 5
    assert get([(3, "a"), (5, "b")], "a") == 3


def test_get_missing():
    assert get([(3, "a")], "z") == 0


def test_insert_new():
    h = []
    assert insert_or_update(h, (4, "a")) is None
    assert h == [(4, "a")]


def test_insert_new_keeps_heap_order():
    h = [(2, "a")]
    insert_or_update(h, (1, "b"))
    assert h[0] == (1, "b")
    assert sorted(h) == [(1, "b"), (2, "a")]


def test_update_existing():
    h = [(2, "a"), (5, "b")]
    assert insert_or_update(h, (1, "b")) is None
    assert len(h) == 2
    assert get(h, "b") == 1
    assert get(h, "a") == 2


def test_update_existing_single():
    h = [(9, "a")]
    insert_or_update(h, (3, "a"))
    assert h == [(3, "a")]
