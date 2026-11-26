import heapq
import math

import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


# Notes on test design:
# - Node defines no ordering, so heap entries with equal distances would make
#   heapq compare Node objects and raise TypeError. Every graph below is built so
#   that tentative distances in the heap are distinct.
# - Node's default list arguments are shared between instances, so every node is
#   constructed with its own explicit `successors` list.


def make_graph(names, edges):
    """Build Node objects and a length_by_edge dict from (tail, head, length) triples.

    Successors are appended in the order the edges are listed.
    """
    nodes = {name: Node(name, successors=[]) for name in names}
    length_by_edge = {}
    for tail, head, length in edges:
        u, v = nodes[tail], nodes[head]
        u.successors.append(v)
        length_by_edge[(u, v)] = length
    return nodes, length_by_edge


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

def test_get_empty_heap_returns_zero():
    assert get([], "a") == 0


def test_get_returns_distance_of_matching_entry():
    assert get([(4, "a"), (7, "b")], "b") == 7


def test_get_missing_node_returns_zero_not_inf():
    assert get([(4, "a")], "z") == 0


def test_get_returns_first_matching_entry():
    assert get([(3, "a"), (9, "a")], "a") == 3


# ---------------------------------------------------------------------------
# insert_or_update
# ---------------------------------------------------------------------------

def test_insert_into_empty_heap_appends_entry():
    heap = []
    assert insert_or_update(heap, (4, "a")) is None
    assert heap == [(4, "a")]


def test_insert_new_entries_keeps_minimum_at_root():
    heap = []
    for item in [(5, "a"), (2, "b"), (9, "c")]:
        insert_or_update(heap, item)
    assert len(heap) == 3
    assert heap[0] == (2, "b")


def test_insert_new_entries_pop_in_ascending_distance_order():
    heap = []
    for item in [(5, "a"), (2, "b"), (9, "c")]:
        insert_or_update(heap, item)
    popped = [heapq.heappop(heap) for _ in range(3)]
    assert popped == [(2, "b"), (5, "a"), (9, "c")]


def test_update_existing_node_replaces_entry_without_duplicating():
    heap = [(2, "b"), (5, "a"), (9, "c")]
    assert insert_or_update(heap, (1, "c")) is None
    assert len(heap) == 3
    assert sorted(heap) == [(1, "c"), (2, "b"), (5, "a")]
    assert get(heap, "c") == 1


def test_update_existing_node_does_not_add_new_entry_for_same_node():
    heap = [(3, "x")]
    insert_or_update(heap, (1, "x"))
    insert_or_update(heap, (2, "x"))
    assert [n for _, n in heap].count("x") == 1


# ---------------------------------------------------------------------------
# shortest_path_length: basic cases
# ---------------------------------------------------------------------------

def test_start_equals_goal_returns_zero():
    nodes, lengths = make_graph(["A"], [])
    assert shortest_path_length(lengths, nodes["A"], nodes["A"]) == 0


def test_single_edge_returns_edge_length():
    nodes, lengths = make_graph(["A", "B"], [("A", "B", 5)])
    assert shortest_path_length(lengths, nodes["A"], nodes["B"]) == 5


def test_result_is_integer_type_for_integer_weights():
    nodes, lengths = make_graph(["A", "B", "C"], [("A", "B", 4), ("B", "C", 5)])
    result = shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert result == 9
    assert type(result) is int


@pytest.mark.parametrize(
    "n_edges, weight, expected",
    [
        (1, 1, 1),
        (3, 2, 6),
        (10, 7, 70),
        (300, 1, 300),
    ],
)
def test_chain_sums_all_edge_lengths(n_edges, weight, expected):
    names = [f"n{i}" for i in range(n_edges + 1)]
    edges = [(f"n{i}", f"n{i + 1}", weight) for i in range(n_edges)]
    nodes, lengths = make_graph(names, edges)
    result = shortest_path_length(lengths, nodes["n0"], nodes[f"n{n_edges}"])
    assert result == expected


def test_float_weights_give_exact_sum():
    nodes, lengths = make_graph(
        ["A", "B", "C"], [("A", "B", 0.5), ("B", "C", 0.25)]
    )
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 0.75


def test_very_large_integer_weights_are_exact():
    big = 10**18
    nodes, lengths = make_graph(
        ["A", "B", "C"], [("A", "B", big), ("B", "C", big)]
    )
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 2 * big


# ---------------------------------------------------------------------------
# shortest_path_length: choosing the shortest route
# ---------------------------------------------------------------------------

def test_diamond_prefers_later_discovered_shorter_route():
    # Shortest A->D is A->B->C->D = 1 + 2 + 1 = 4.
    # Alternatives: A->B->D = 8, A->C->D = 5.
    nodes, lengths = make_graph(
        ["A", "B", "C", "D"],
        [
            ("A", "B", 1),
            ("A", "C", 4),
            ("B", "C", 2),
            ("C", "D", 1),
            ("B", "D", 7),
        ],
    )
    assert shortest_path_length(lengths, nodes["A"], nodes["D"]) == 4


@pytest.mark.parametrize(
    "goal, expected",
    [
        ("R", 0),
        ("Y", 3),
        ("X", 10),
        ("Z", 11),
        ("W", 23),
    ],
)
def test_out_tree_returns_distance_to_each_node(goal, expected):
    # Out-tree: R->X(10), R->Y(3), X->Z(1), Y->W(20).
    nodes, lengths = make_graph(
        ["R", "X", "Y", "Z", "W"],
        [("R", "X", 10), ("R", "Y", 3), ("X", "Z", 1), ("Y", "W", 20)],
    )
    assert shortest_path_length(lengths, nodes["R"], nodes[goal]) == expected


def test_cycle_does_not_prevent_finding_goal():
    # A->B(1), B->A(1), B->C(1): shortest A->C is 2.
    nodes, lengths = make_graph(
        ["A", "B", "C"],
        [("A", "B", 1), ("B", "A", 1), ("B", "C", 1)],
    )
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 2


# ---------------------------------------------------------------------------
# shortest_path_length: unreachable goals and directionality
# ---------------------------------------------------------------------------

def test_unreachable_goal_returns_infinity():
    nodes, lengths = make_graph(["A", "B", "C"], [("A", "B", 3)])
    result = shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert result == float("inf")
    assert math.isinf(result)


def test_start_without_successors_returns_infinity_for_other_goal():
    nodes, lengths = make_graph(["A", "B"], [])
    assert shortest_path_length(lengths, nodes["A"], nodes["B"]) == float("inf")


def test_edges_are_directed_reverse_direction_is_unreachable():
    nodes, lengths = make_graph(["A", "B"], [("A", "B", 3)])
    assert shortest_path_length(lengths, nodes["B"], nodes["A"]) == float("inf")


def test_goal_matched_by_identity_not_by_value():
    nodes, lengths = make_graph(["A", "B"], [("A", "B", 3)])
    impostor = Node("B", successors=[])
    assert shortest_path_length(lengths, nodes["A"], impostor) == float("inf")


# ---------------------------------------------------------------------------
# shortest_path_length: error conditions and side effects
# ---------------------------------------------------------------------------

def test_missing_edge_length_raises_key_error():
    nodes, _ = make_graph(["A", "B"], [("A", "B", 1)])
    with pytest.raises(KeyError):
        shortest_path_length({}, nodes["A"], nodes["B"])


def test_none_start_node_raises_attribute_error():
    goal = Node("G", successors=[])
    with pytest.raises(AttributeError):
        shortest_path_length({}, None, goal)


def test_does_not_mutate_length_by_edge():
    nodes, lengths = make_graph(
        ["A", "B", "C"], [("A", "B", 2), ("B", "C", 3), ("A", "C", 9)]
    )
    snapshot = dict(lengths)
    shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert lengths == snapshot


def test_does_not_mutate_graph_successor_lists():
    nodes, lengths = make_graph(
        ["A", "B", "C"], [("A", "B", 2), ("B", "C", 3)]
    )
    before = {name: [s.value for s in n.successors] for name, n in nodes.items()}
    shortest_path_length(lengths, nodes["A"], nodes["C"])
    after = {name: [s.value for s in n.successors] for name, n in nodes.items()}
    assert after == before


def test_repeated_calls_return_same_result():
    nodes, lengths = make_graph(
        ["A", "B", "C", "D"],
        [("A", "B", 1), ("A", "C", 4), ("B", "C", 2), ("C", "D", 1), ("B", "D", 7)],
    )
    first = shortest_path_length(lengths, nodes["A"], nodes["D"])
    second = shortest_path_length(lengths, nodes["A"], nodes["D"])
    assert first == second == 4
