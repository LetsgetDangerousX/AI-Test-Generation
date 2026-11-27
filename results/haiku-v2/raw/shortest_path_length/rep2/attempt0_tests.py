import math
from heapq import heappop

import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


def build_graph(edge_specs, extra_nodes=()):
    """Build Node objects and a length_by_edge dict from (source, target, length) triples.

    Every Node gets its own successors list so no mutable default is shared.
    """
    nodes = {}

    def get_node(name):
        if name not in nodes:
            nodes[name] = Node(value=name, successors=[])
        return nodes[name]

    for name in extra_nodes:
        get_node(name)

    length_by_edge = {}
    for source, target, length in edge_specs:
        src = get_node(source)
        dst = get_node(target)
        if dst not in src.successors:
            src.successors.append(dst)
        length_by_edge[(src, dst)] = length
    return nodes, length_by_edge


def run(nodes, lengths, start, goal):
    return shortest_path_length(lengths, nodes[start], nodes[goal])


def chain_edges(weights):
    return [(f"n{i}", f"n{i + 1}", w) for i, w in enumerate(weights)]


# ---------------------------------------------------------------------------
# shortest_path_length: basic and boundary cases
# ---------------------------------------------------------------------------

def test_start_equals_goal_without_edges_returns_zero():
    nodes, lengths = build_graph([], extra_nodes=["S"])
    assert run(nodes, lengths, "S", "S") == 0


def test_start_equals_goal_with_outgoing_edges_returns_zero():
    nodes, lengths = build_graph([("S", "A", 3)])
    assert run(nodes, lengths, "S", "S") == 0


def test_goal_with_no_path_returns_infinity():
    nodes, lengths = build_graph([("S", "A", 1)], extra_nodes=["G"])
    result = run(nodes, lengths, "S", "G")
    assert math.isinf(result)
    assert result == float("inf")


def test_empty_graph_with_separate_nodes_returns_infinity():
    nodes, lengths = build_graph([], extra_nodes=["S", "G"])
    assert run(nodes, lengths, "S", "G") == float("inf")


def test_goal_node_not_in_graph_returns_infinity():
    nodes, lengths = build_graph([("S", "A", 1)])
    outside = Node(value="X", successors=[])
    assert shortest_path_length(lengths, nodes["S"], outside) == float("inf")


@pytest.mark.parametrize("weight", [1, 2, 7, 0.5, 0.001, 1000000000])
def test_single_edge_returns_its_length(weight):
    nodes, lengths = build_graph([("S", "G", weight)])
    assert run(nodes, lengths, "S", "G") == weight


@pytest.mark.parametrize(
    "weights, expected",
    [
        ([1], 1),
        ([1, 2], 3),
        ([1, 2, 3], 6),
        ([0.5, 0.25, 4], 4.75),
        ([10, 20, 30, 40], 100),
    ],
)
def test_chain_returns_sum_of_lengths(weights, expected):
    nodes, lengths = build_graph(chain_edges(weights))
    goal = f"n{len(weights)}"
    assert run(nodes, lengths, "n0", goal) == expected


def test_long_chain_of_200_unit_edges():
    nodes, lengths = build_graph(chain_edges([1] * 200))
    assert run(nodes, lengths, "n0", "n200") == 200


def test_float_sum_is_exact_same_float_as_python_addition():
    nodes, lengths = build_graph([("S", "A", 0.1), ("A", "G", 0.2)])
    assert run(nodes, lengths, "S", "G") == 0.1 + 0.2


# ---------------------------------------------------------------------------
# shortest_path_length: choosing among paths
# ---------------------------------------------------------------------------

def test_shorter_two_hop_path_beats_direct_edge():
    # Direct S->G costs 10; S->A->G costs 1 + 2 = 3.
    nodes, lengths = build_graph([
        ("S", "A", 1),
        ("S", "G", 10),
        ("A", "G", 2),
    ])
    assert run(nodes, lengths, "S", "G") == 3


def test_direct_edge_beats_longer_path():
    # Direct S->G costs 2; S->A->B->G costs 1 + 5 + 5 = 11.
    nodes, lengths = build_graph([
        ("S", "G", 2),
        ("S", "A", 1),
        ("A", "B", 5),
        ("B", "G", 5),
    ])
    assert run(nodes, lengths, "S", "G") == 2


def test_greedy_pitfall_requires_updating_tentative_distance():
    # S->A direct costs 4; S->B->A costs 1 + 2 = 3, then A->G costs 1.
    nodes, lengths = build_graph([
        ("S", "A", 4),
        ("S", "B", 1),
        ("B", "A", 2),
        ("A", "G", 1),
    ])
    assert run(nodes, lengths, "S", "G") == 4


def test_improvement_found_after_intermediate_node_expanded():
    # S->A=2, S->B=6, A->C=2, B->C=1, C->G=3, A->G=9.
    # Best: S->A->C->G = 2 + 2 + 3 = 7.
    nodes, lengths = build_graph([
        ("S", "A", 2),
        ("S", "B", 6),
        ("A", "C", 2),
        ("B", "C", 1),
        ("C", "G", 3),
        ("A", "G", 9),
    ])
    assert run(nodes, lengths, "S", "G") == 7


def test_cycle_back_to_start_does_not_change_result():
    # S->A->S is a cycle; best path S->A->G = 1 + 4 = 5.
    nodes, lengths = build_graph([
        ("S", "A", 1),
        ("A", "S", 1),
        ("A", "G", 4),
    ])
    assert run(nodes, lengths, "S", "G") == 5


@pytest.mark.parametrize("goal_index", [0, 9, 49])
def test_star_graph_returns_goal_leaf_length(goal_index):
    edges = [("S", f"L{i}", i + 1) for i in range(50)]
    nodes, lengths = build_graph(edges)
    assert run(nodes, lengths, "S", f"L{goal_index}") == goal_index + 1


# ---------------------------------------------------------------------------
# shortest_path_length: directionality
# ---------------------------------------------------------------------------

def test_edges_are_directed_reverse_direction_unreachable():
    nodes, lengths = build_graph([("G", "S", 1)])
    assert run(nodes, lengths, "S", "G") == float("inf")


def test_edge_in_its_own_direction_is_reachable():
    nodes, lengths = build_graph([("G", "S", 1)])
    assert run(nodes, lengths, "G", "S") == 1


# ---------------------------------------------------------------------------
# shortest_path_length: error conditions and input handling
# ---------------------------------------------------------------------------

def test_missing_length_for_successor_edge_raises_key_error():
    nodes, _ = build_graph([("S", "A", 1)])
    with pytest.raises(KeyError):
        shortest_path_length({}, nodes["S"], nodes["A"])


def test_inputs_are_not_mutated():
    nodes, lengths = build_graph([("S", "A", 2), ("A", "G", 3), ("S", "G", 9)])
    lengths_before = dict(lengths)
    successors_before = {name: list(n.successors) for name, n in nodes.items()}

    result = shortest_path_length(lengths, nodes["S"], nodes["G"])

    assert result == 5
    assert lengths == lengths_before
    assert {name: list(n.successors) for name, n in nodes.items()} == successors_before


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "heap, wanted, expected",
    [
        ([(3, "a"), (5, "b")], "a", 3),
        ([(3, "a"), (5, "b")], "b", 5),
        ([(3, "a"), (5, "b")], "c", 0),
        ([], "a", 0),
        ([(0.5, "x")], "x", 0.5),
    ],
)
def test_get_returns_distance_or_zero_when_absent(heap, wanted, expected):
    assert get(heap, wanted) == expected


def test_get_missing_node_returns_int_zero():
    heap = [(3, "a")]
    result = get(heap, "missing")
    assert result == 0
    assert type(result) is int


def test_get_does_not_modify_heap():
    heap = [(3, "a"), (5, "b")]
    snapshot = list(heap)
    get(heap, "b")
    get(heap, "zzz")
    assert heap == snapshot


def test_get_uses_identity_for_node_objects():
    n1 = Node(value="one", successors=[])
    n2 = Node(value="two", successors=[])
    heap = [(4, n1)]
    assert get(heap, n1) == 4
    assert get(heap, n2) == 0


# ---------------------------------------------------------------------------
# insert_or_update
# ---------------------------------------------------------------------------

def test_insert_into_empty_heap_adds_entry():
    heap = []
    result = insert_or_update(heap, (4, "a"))
    assert result is None
    assert heap == [(4, "a")]


def test_insert_new_node_pushes_and_keeps_heap_order():
    heap = [(1, "a")]
    insert_or_update(heap, (3, "b"))
    assert heap == [(1, "a"), (3, "b")]

    insert_or_update(heap, (0.5, "c"))
    assert heap == [(0.5, "c"), (3, "b"), (1, "a")]


def test_update_existing_node_replaces_in_place_without_growing():
    heap = [(1, "a"), (3, "b")]
    insert_or_update(heap, (2, "b"))
    assert len(heap) == 2
    assert heap == [(1, "a"), (2, "b")]


def test_update_root_entry_to_smaller_distance():
    heap = [(1, "a"), (3, "b")]
    insert_or_update(heap, (0.5, "a"))
    assert heap == [(0.5, "a"), (3, "b")]


def test_insert_returns_none_for_new_and_existing_nodes():
    heap = [(1, "a")]
    assert insert_or_update(heap, (9, "z")) is None
    assert insert_or_update(heap, (0, "a")) is None


def test_inserted_distinct_nodes_drain_in_sorted_order():
    heap = []
    for dist, name in [(5, "e"), (1, "a"), (4, "d"), (2, "b"), (3, "c")]:
        insert_or_update(heap, (dist, name))
    drained = [heappop(heap) for _ in range(5)]
    assert drained == [(1, "a"), (2, "b"), (3, "c"), (4, "d"), (5, "e")]
