import heapq

import pytest

from node import Node
from shortest_path_length import shortest_path_length, get, insert_or_update


class OrderedNode(Node):
    """Node that can break ties when heap tuples have equal distances."""

    def __lt__(self, other):
        return self.value < other.value


def build(edges, extra=()):
    """Build nodes and a length dict from (source, target, length) triples."""
    nodes = {}
    names = [name for u, v, _ in edges for name in (u, v)] + list(extra)
    for name in names:
        if name not in nodes:
            nodes[name] = OrderedNode(name, successors=[])
    lengths = {}
    for u, v, length in edges:
        nodes[u].successors.append(nodes[v])
        lengths[nodes[u], nodes[v]] = length
    return nodes, lengths


def solve(edges, start, goal, extra=()):
    nodes, lengths = build(edges, extra)
    return shortest_path_length(lengths, nodes[start], nodes[goal])


def test_start_is_goal_without_edges():
    assert solve([], "A", "A", extra=["A"]) == 0


def test_start_is_goal_with_cycle():
    assert solve([("A", "B", 2), ("B", "A", 3)], "A", "A") == 0


@pytest.mark.parametrize("length", [1, 7, 0.5, 10**12])
def test_single_edge(length):
    assert solve([("A", "B", length)], "A", "B") == length


def test_edge_direction_is_respected():
    assert solve([("A", "B", 4)], "B", "A") == float("inf")


def test_isolated_goal_is_unreachable():
    assert solve([("A", "B", 1)], "A", "Z", extra=["Z"]) == float("inf")


def test_isolated_start_is_unreachable():
    assert solve([("A", "B", 1)], "Z", "B", extra=["Z"]) == float("inf")


def test_unreachable_goal_with_cycle_terminates():
    edges = [("A", "B", 1), ("B", "C", 2), ("C", "A", 3)]
    assert solve(edges, "A", "Z", extra=["Z"]) == float("inf")


@pytest.mark.parametrize(
    "goal, expected", [("A", 0), ("B", 2), ("C", 5), ("D", 9)]
)
def test_chain_distances(goal, expected):
    edges = [("A", "B", 2), ("B", "C", 3), ("C", "D", 4)]
    assert solve(edges, "A", goal) == expected


def test_start_in_middle_of_chain():
    edges = [("A", "B", 2), ("B", "C", 3), ("C", "D", 4)]
    assert solve(edges, "B", "D") == 7


@pytest.mark.parametrize(
    "edges",
    [
        [("A", "C", 10), ("A", "B", 1), ("B", "C", 2)],
        [("A", "B", 1), ("A", "C", 10), ("B", "C", 2)],
    ],
)
def test_indirect_path_improves_direct_edge(edges):
    assert solve(edges, "A", "C") == 3


@pytest.mark.parametrize(
    "edges",
    [
        [("A", "C", 2), ("A", "B", 1), ("B", "C", 5)],
        [("A", "B", 1), ("A", "C", 2), ("B", "C", 5)],
    ],
)
def test_worse_later_path_does_not_replace_better(edges):
    assert solve(edges, "A", "C") == 2


def test_diamond_best_route_found_second():
    edges = [("A", "B", 1), ("A", "C", 4), ("B", "D", 6), ("C", "D", 1)]
    assert solve(edges, "A", "D") == 5


def test_diamond_best_route_found_first():
    edges = [("A", "B", 1), ("A", "C", 4), ("B", "D", 4), ("C", "D", 6)]
    assert solve(edges, "A", "D") == 5


def test_more_edges_can_be_shorter():
    edges = [("A", "B", 1), ("A", "D", 10), ("B", "C", 1), ("C", "D", 1)]
    assert solve(edges, "A", "D") == 3


def test_greedy_first_step_is_not_always_best():
    edges = [("A", "B", 1), ("A", "C", 3), ("B", "D", 10), ("C", "D", 1)]
    assert solve(edges, "A", "D") == 4


def test_self_loop_is_ignored():
    assert solve([("A", "A", 5), ("A", "B", 2)], "A", "B") == 2


def test_back_edge_to_visited_node():
    edges = [("A", "B", 1), ("B", "A", 1), ("B", "C", 2)]
    assert solve(edges, "A", "C") == 3


def test_equal_distances_between_nodes():
    edges = [("A", "B", 1), ("A", "C", 1), ("B", "D", 1), ("C", "D", 2)]
    assert solve(edges, "A", "D") == 2


def test_float_lengths():
    edges = [("A", "B", 0.5), ("B", "C", 0.25), ("A", "C", 1.5)]
    assert solve(edges, "A", "C") == 0.75


def test_long_chain():
    edges = [(i, i + 1, 2) for i in range(100)]
    assert solve(edges, 0, 100) == 200


def test_goal_with_outgoing_edges():
    edges = [("A", "B", 3), ("B", "C", 1)]
    assert solve(edges, "A", "B") == 3


def test_goal_is_matched_by_identity_not_value():
    start = OrderedNode("A", successors=[])
    reachable = OrderedNode("B", successors=[])
    lookalike = OrderedNode("B", successors=[])
    start.successors.append(reachable)
    lengths = {(start, reachable): 1}
    assert shortest_path_length(lengths, start, lookalike) == float("inf")


def test_plain_nodes_without_ties():
    end = Node("C", successors=[])
    middle = Node("B", successors=[end])
    start = Node("A", successors=[middle])
    lengths = {(start, middle): 4, (middle, end): 5}
    assert shortest_path_length(lengths, start, end) == 9


def test_inputs_are_not_mutated():
    nodes, lengths = build([("A", "B", 1), ("B", "C", 2)])
    original = dict(lengths)
    assert shortest_path_length(lengths, nodes["A"], nodes["C"]) == 3
    assert lengths == original
    assert nodes["A"].successors == [nodes["B"]]
    assert nodes["B"].successors == [nodes["C"]]


def test_repeated_calls_give_same_result():
    nodes, lengths = build([("A", "B", 1), ("B", "C", 2)])
    first = shortest_path_length(lengths, nodes["A"], nodes["C"])
    second = shortest_path_length(lengths, nodes["A"], nodes["C"])
    assert (first, second) == (3, 3)


def test_get_empty_heap_returns_zero():
    assert get([], "a") == 0


def test_get_missing_node_returns_zero():
    assert get([(3, "a"), (5, "b")], "z") == 0


@pytest.mark.parametrize("node, expected", [("a", 3), ("b", 5), ("c", 8)])
def test_get_existing_node(node, expected):
    assert get([(3, "a"), (5, "b"), (8, "c")], node) == expected


def test_get_uses_equality():
    stored = tuple([1, 2])
    wanted = tuple([1, 2])
    assert get([(6, stored)], wanted) == 6


def test_get_does_not_modify_heap():
    heap = [(3, "a"), (5, "b")]
    get(heap, "b")
    assert heap == [(3, "a"), (5, "b")]


def test_insert_into_empty_heap():
    heap = []
    assert insert_or_update(heap, (4, "a")) is None
    assert heap == [(4, "a")]


def test_insert_smaller_item_goes_to_root():
    heap = [(4, "a"), (6, "b")]
    insert_or_update(heap, (1, "c"))
    assert heap[0] == (1, "c")
    assert [heapq.heappop(heap) for _ in range(3)] == [
        (1, "c"), (4, "a"), (6, "b")
    ]


def test_update_existing_root():
    heap = [(4, "a"), (6, "b")]
    assert insert_or_update(heap, (2, "a")) is None
    assert heap == [(2, "a"), (6, "b")]


def test_update_existing_non_root():
    heap = [(1, "a"), (9, "b"), (7, "c")]
    insert_or_update(heap, (5, "b"))
    assert heap == [(1, "a"), (5, "b"), (7, "c")]


def test_update_overwrites_with_larger_distance():
    heap = [(1, "a"), (3, "b")]
    insert_or_update(heap, (8, "b"))
    assert heap == [(1, "a"), (8, "b")]


def test_insert_same_distance_different_node():
    heap = [(2, "a")]
    insert_or_update(heap, (2, "b"))
    assert sorted(heap) == [(2, "a"), (2, "b")]
